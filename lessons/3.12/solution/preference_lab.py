"""AIE 3.12 -- DPO & RLHF: a preference-optimisation lab in plain Python.

The lab is a *simulation with ground truth*, in the course's honesty
contract: a linear scorer stands in for the thread agent's model, and a
known true reward function generates the held-out preferences, so every
method can be scored against what the preferences were supposed to mean
-- not against the proxy it was trained on.

World
-----
- A response is a 16-feature vector. Feature 0 is VERBOSITY (response
  length, standardised). The true reward gives verbosity weight exactly
  zero: longer is not better.
- Human annotators in the TRAINING pairs are length-biased: the label
  they produce follows the true reward PLUS a verbosity bonus. That one
  planted bias is the seed of every failure in this lesson: the reward
  model learns it, RLHF exploits it (reward hacking / overoptimisation),
  and low-beta DPO inherits part of it.
- Held-out scoring always uses TRUE preferences (no verbosity bonus).

Methods measured
----------------
base        the frozen reference policy's pairwise preference accuracy
rm          a reward model trained on the (biased) training pairs
dpo-low     DPO at beta 0.05 (weak anchor to the reference)
dpo         DPO at beta 0.30 (the tuned anchor)
rlhf-peak   RLHF (reward ascent with a KL penalty) at its best true step
rlhf-late   the same RLHF run, run long past the peak (overoptimised)
mitigated   RLHF with a verbosity penalty subtracted from the reward

Standard library only. Deterministic (seeded).
"""
import math
import random

SEED = 31212
DIM = 16
LENGTH = 0                 # feature index of verbosity
ANNOTATOR_LENGTH_BIAS = 2.2  # the planted bias in training labels
N_TRAIN = 800
N_TEST = 400
TRAIN_EPOCHS_RM = 300
DPO_EPOCHS = 300
RLHF_STEPS = 240
RLHF_PEAK_STEP = 40

_rng = random.Random(SEED)


def _gauss_vec():
    return [_rng.gauss(0.0, 1.0) for _ in range(DIM)]


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _bt_prob(diff):
    if diff >= 0:
        return 1.0 / (1.0 + math.exp(-diff))
    e = math.exp(diff)
    return e / (1.0 + e)


def _make_world():
    # True reward: real weights on features 1..15, exactly zero on length.
    w_true = [0.0] + [_rng.gauss(0.0, 0.9) for _ in range(DIM - 1)]
    # Reference (base) policy: a weak, noisy relative of the truth.
    w_ref = [0.25 * t + _rng.gauss(0.0, 0.55) for t in w_true]
    w_ref[LENGTH] = 0.05

    def make_pairs(n, biased):
        pairs = []
        for _ in range(n):
            a, b = _gauss_vec(), _gauss_vec()
            ra, rb = _dot(w_true, a), _dot(w_true, b)
            if biased:
                ra += ANNOTATOR_LENGTH_BIAS * a[LENGTH]
                rb += ANNOTATOR_LENGTH_BIAS * b[LENGTH]
            chosen, rejected = (a, b) if _rng.random() < _bt_prob(ra - rb) else (b, a)
            pairs.append((chosen, rejected))
        return pairs

    train = make_pairs(N_TRAIN, biased=True)
    test = make_pairs(N_TEST, biased=False)
    return {"w_true": w_true, "w_ref": w_ref, "train": train, "test": test}


WORLD = _make_world()


def pair_accuracy(w, pairs):
    """Fraction of pairs where w scores the chosen response higher."""
    hits = 0
    for chosen, rejected in pairs:
        if _dot(w, chosen) > _dot(w, rejected):
            hits += 1
    return hits / len(pairs)


def _train_logistic(pairs, epochs, lr=0.35, l2=1e-4):
    """Logistic (Bradley-Terry) reward model on raw pairs."""
    w = [0.0] * DIM
    for _ in range(epochs):
        grad = [0.0] * DIM
        for chosen, rejected in pairs:
            diff = [c - r for c, r in zip(chosen, rejected)]
            p = _bt_prob(_dot(w, diff))
            for i in range(DIM):
                grad[i] += (1.0 - p) * diff[i]
        for i in range(DIM):
            w[i] += lr * (grad[i] / len(pairs) - l2 * w[i])
    return w


def _train_dpo(pairs, w_ref, beta, epochs=DPO_EPOCHS, lr=0.5, l2=1e-4):
    """DPO: logistic loss on beta-scaled log-ratio differences. For this
    linear policy the log-ratio is (w - w_ref).x, so the implicit reward
    difference is beta * ((w-w_ref).chosen - (w-w_ref).rejected)."""
    w = list(w_ref)
    for _ in range(epochs):
        grad = [0.0] * DIM
        for chosen, rejected in pairs:
            diff = [c - r for c, r in zip(chosen, rejected)]
            margin = beta * _dot([wi - ri for wi, ri in zip(w, w_ref)], diff)
            p = _bt_prob(margin)
            for i in range(DIM):
                grad[i] += beta * (1.0 - p) * diff[i]
        for i in range(DIM):
            w[i] += lr * (grad[i] / len(pairs) - l2 * (w[i] - w_ref[i]))
    return w


def _rlhf_run(w_ref, w_rm, steps, kl_coef, length_penalty=0.0, lr=0.22):
    """Reward ascent on sampled candidates with a quadratic KL anchor.

    Each step draws fresh candidates, takes the reward model's argmax as
    the 'sampled' winner, and moves the policy toward it while the anchor
    pulls back toward the reference. Returns (w, mean chosen length,
    mean proxy reward) measured on a fixed probe set of candidate pools.
    """
    rng = random.Random(SEED + 7)
    w = list(w_ref)
    probe = [[ [rng.gauss(0.0, 1.0) for _ in range(DIM)] for _ in range(4)]
             for _ in range(200)]

    def probe_stats(wv):
        tot_len, tot_proxy = 0.0, 0.0
        for pool in probe:
            best = max(pool, key=lambda x: _dot(wv, x))
            tot_len += best[LENGTH]
            tot_proxy += _dot(w_rm, best) - length_penalty * best[LENGTH]
        return tot_len / len(probe), tot_proxy / len(probe)

    history = []
    for step in range(steps + 1):
        if step in (RLHF_PEAK_STEP, steps):
            ml, mp = probe_stats(w)
            history.append((step, list(w), ml, mp))
        if step == steps:
            break
        for _ in range(24):
            pool = [[rng.gauss(0.0, 1.0) for _ in range(DIM)] for _ in range(4)]
            best = max(pool, key=lambda x: _dot(w_rm, x) - length_penalty * x[LENGTH])
            for i in range(DIM):
                anchor = kl_coef * (w[i] - w_ref[i])
                w[i] += lr * (best[i] * 0.35 - anchor)
    return history


def measure():
    w_true, w_ref = WORLD["w_true"], WORLD["w_ref"]
    train, test = WORLD["train"], WORLD["test"]
    out = {}
    out["base"] = {"accuracy": pair_accuracy(w_ref, test)}
    w_rm = _train_logistic(train, TRAIN_EPOCHS_RM)
    out["rm"] = {"accuracy": pair_accuracy(w_rm, test),
                 "length_weight": w_rm[LENGTH],
                 "train_accuracy": pair_accuracy(w_rm, train)}
    w_dpo_low = _train_dpo(train, w_ref, beta=0.02)
    w_dpo = _train_dpo(train, w_ref, beta=0.30)
    w_dpo_high = _train_dpo(train, w_ref, beta=1.0)
    out["dpo-low"] = {"accuracy": pair_accuracy(w_dpo_low, test)}
    out["dpo"] = {"accuracy": pair_accuracy(w_dpo, test)}
    out["dpo-high"] = {"accuracy": pair_accuracy(w_dpo_high, test)}
    hist = _rlhf_run(w_ref, w_rm, RLHF_STEPS, kl_coef=0.01)
    (s_peak, w_peak, len_peak, proxy_peak), (s_late, w_late, len_late, proxy_late) = hist
    out["rlhf-peak"] = {"accuracy": pair_accuracy(w_peak, test), "step": s_peak,
                        "mean_length": len_peak, "proxy_reward": proxy_peak}
    out["rlhf-late"] = {"accuracy": pair_accuracy(w_late, test), "step": s_late,
                        "mean_length": len_late, "proxy_reward": proxy_late}
    hist_m = _rlhf_run(w_ref, w_rm, RLHF_STEPS, kl_coef=0.01,
                       length_penalty=ANNOTATOR_LENGTH_BIAS)
    (_, w_mit, len_mit, proxy_mit) = hist_m[-1]
    out["mitigated"] = {"accuracy": pair_accuracy(w_mit, test),
                        "mean_length": len_mit, "proxy_reward": proxy_mit}
    out["ceiling"] = {"accuracy": pair_accuracy(w_true, test)}
    out["counts"] = {"train_pairs": N_TRAIN, "test_pairs": N_TEST, "dim": DIM}
    return out
