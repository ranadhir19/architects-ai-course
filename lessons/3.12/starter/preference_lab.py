"""AIE 3.12 -- DPO & RLHF: a preference-optimisation lab in plain Python.

STARTER: the world, data and scoring are given; the three training
functions are yours to implement (see the TODO stubs).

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
    """TODO: implement the Bradley-Terry reward model (see solution README pointers in the lesson)."""
    raise NotImplementedError("TODO: implement _train_logistic")


def _train_dpo(pairs, w_ref, beta, epochs=DPO_EPOCHS, lr=0.5, l2=1e-4):
    """TODO: implement DPO training at the given beta."""
    raise NotImplementedError("TODO: implement _train_dpo")


def _rlhf_run(w_ref, w_rm, steps, kl_coef, length_penalty=0.0, lr=0.22):
    """TODO: implement the RLHF reward-ascent run; return the peak/late history rows."""
    raise NotImplementedError("TODO: implement _rlhf_run")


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
