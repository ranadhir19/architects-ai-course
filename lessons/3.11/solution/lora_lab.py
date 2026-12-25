"""AIE 3.11 LoRA & QLoRA lab: low-rank adaptation of a frozen base model,
simulated in plain Python (standard library only, no GPU, no transformer).

The model is a small linear classifier standing in for the thread agent's
model on a specialised task: routing records-desk items into six queues --
the specialised task the thread agent's evaluation suite (lesson 3.07)
scores. The base model is a general router. The specialised task's true
decision rule differs from the base rule by a low-rank update of rank
TRUE_RANK: W_star = W0 + B_true @ A_true. That is the lesson's premise
made measurable: if the change a task needs is low-rank, a low-rank
adapter can learn it; if the adapter's rank is below the rank the task
needs, no amount of training on the same data closes the gap.

Honesty notes: this is a training-dynamics simulation on a synthetic,
seeded task, not a fine-tune of a real language model. It measures what
LoRA itself claims -- parameter counts, memory footprints, and accuracy
before and after adaptation under a held-out eval in the 3.07 discipline
-- on a task whose ground truth is known exactly. Adapters are trained by
full-batch gradient descent (Adam) on cross-entropy. Memory is counted
from parameter counts times bits, plus the scale values a quantised
scheme must store. Every number is deterministic and re-derived by
validate.py (check_harness_311).

Methods compared, all scored on the same held-out test set:
  base        the frozen base model, untouched
  prompting   the frozen base plus few-shot conditioning, modelled as a
              prototype correction: each class gains a bonus proportional
              to the input's alignment with that class's few-shot mean,
              with the single strength chosen on the few-shot set itself.
              It is the strongest thing a prompt can do in this stand-in:
              shift decisions toward the demonstrated classes. It changes
              no weight.
  lora-r      LoRA adapters of rank r trained on the training set with
              the base weights frozen (A random, B zero at init, so the
              update starts at exactly zero)
  qlora-8     the base first quantised to 4 bits per row (and frozen in
              that form), then rank-8 LoRA adapters trained the same way
  ceiling     a rank-K adapter, which spans the full update space -- the
              full-fine-tune reference for accuracy and cost
A probe set, labelled by a different rule the training data never shows,
measures what adaptation cannot teach: the adapted model is scored on it
against the untouched base.
"""
import math, random

D = 24            # input features per records-desk item
K = 6             # routing queues (classes)
TRUE_RANK = 4     # rank of the specialised task's true update
N_TRAIN = 240
N_TEST = 120
N_FEWSHOT = 96    # the prompting baseline's few-shot set (16 per class)
N_PROBE = 120
EPOCHS = 300
LR = 0.05
SEED = 316
BETAS = (0.5, 0.75, 1.0, 1.25, 1.5, 2.0, 2.5, 3.0)


def _gauss_mat(rng, rows, cols, sd):
    return [[rng.gauss(0.0, sd) for _ in range(cols)] for _ in range(rows)]


def _build_world():
    rng = random.Random(SEED)
    w0 = _gauss_mat(rng, K, D, 0.35)
    a_true = _gauss_mat(rng, TRUE_RANK, D, 0.55)
    b_true = _gauss_mat(rng, K, TRUE_RANK, 0.65)
    w_star = [[w0[i][j] + sum(b_true[i][t] * a_true[t][j] for t in range(TRUE_RANK))
               for j in range(D)] for i in range(K)]
    a_probe = _gauss_mat(rng, TRUE_RANK, D, 0.55)
    b_probe = _gauss_mat(rng, K, TRUE_RANK, 0.65)
    w_probe = [[w0[i][j] + sum(b_probe[i][t] * a_probe[t][j] for t in range(TRUE_RANK))
                for j in range(D)] for i in range(K)]

    def make(n, w_rule):
        xs, ys = [], []
        for _ in range(n):
            x = [rng.gauss(0.0, 1.0) for _ in range(D)]
            logits = [sum(w_rule[i][j] * x[j] for j in range(D)) for i in range(K)]
            xs.append(x)
            ys.append(max(range(K), key=lambda i: logits[i]))
        return xs, ys

    train_x, train_y = make(N_TRAIN, w_star)
    test_x, test_y = make(N_TEST, w_star)
    probe_x, probe_y = make(N_PROBE, w_probe)
    return {"w0": w0, "w_star": w_star, "train": (train_x, train_y),
            "test": (test_x, test_y),
            "fewshot": (train_x[:N_FEWSHOT], train_y[:N_FEWSHOT]),
            "probe": (probe_x, probe_y)}


WORLD = _build_world()
TOTAL_PARAMS = K * D  # base weight count (the adapted matrix)


def _base_logits(w, xs):
    return [[sum(w[i][j] * x[j] for j in range(D)) for i in range(K)] for x in xs]


def _accuracy(logits_list, ys):
    correct = sum(1 for logits, y in zip(logits_list, ys)
                  if max(range(K), key=lambda i: logits[i]) == y)
    return round(correct / len(ys), 4)


def _softmax(logits):
    m = max(logits)
    exps = [math.exp(v - m) for v in logits]
    s = sum(exps)
    return [e / s for e in exps]


def _train_adapters(base_train_logits, train_x, train_y, rank,
                    epochs=EPOCHS, lr=LR):
    """Full-batch gradient descent (Adam) on cross-entropy for the update
    B @ A on top of the frozen base. A starts random, B starts at zero, so
    the update starts at exactly zero -- the standard LoRA initialisation.
    Returns (A, B)."""
    rng = random.Random(SEED + rank)
    A = _gauss_mat(rng, rank, D, 0.3)
    B = [[0.0] * rank for _ in range(K)]
    mA = [[0.0] * D for _ in range(rank)]
    vA = [[0.0] * D for _ in range(rank)]
    mB = [[0.0] * rank for _ in range(K)]
    vB = [[0.0] * rank for _ in range(K)]
    inv_n = 1.0 / len(train_x)
    b1, b2, eps = 0.9, 0.999, 1e-8
    for ep in range(1, epochs + 1):
        gA = [[0.0] * D for _ in range(rank)]
        gB = [[0.0] * rank for _ in range(K)]
        for x, y, bl in zip(train_x, train_y, base_train_logits):
            h = [sum(at * xj for at, xj in zip(A[t], x)) for t in range(rank)]
            logits = [bl[i] + sum(B[i][t] * h[t] for t in range(rank)) for i in range(K)]
            p = _softmax(logits)
            d = [(p[i] - (1.0 if i == y else 0.0)) * inv_n for i in range(K)]
            for i in range(K):
                di = d[i]
                gBi = gB[i]
                for t in range(rank):
                    gBi[t] += di * h[t]
            dh = [sum(d[i] * B[i][t] for i in range(K)) for t in range(rank)]
            for t in range(rank):
                dht = dh[t]
                gAt = gA[t]
                for j in range(D):
                    gAt[j] += dht * x[j]
        c1 = 1 - b1 ** ep
        c2 = 1 - b2 ** ep
        for t in range(rank):
            for j in range(D):
                g = gA[t][j]
                mA[t][j] = b1 * mA[t][j] + (1 - b1) * g
                vA[t][j] = b2 * vA[t][j] + (1 - b2) * g * g
                A[t][j] -= lr * (mA[t][j] / c1) / (math.sqrt(vA[t][j] / c2) + eps)
        for i in range(K):
            for t in range(rank):
                g = gB[i][t]
                mB[i][t] = b1 * mB[i][t] + (1 - b1) * g
                vB[i][t] = b2 * vB[i][t] + (1 - b2) * g * g
                B[i][t] -= lr * (mB[i][t] / c1) / (math.sqrt(vB[i][t] / c2) + eps)
    return A, B


def _adapter_logits(A, B, xs):
    rank = len(A)
    out = []
    for x in xs:
        h = [sum(A[t][j] * x[j] for j in range(D)) for t in range(rank)]
        out.append([sum(B[i][t] * h[t] for t in range(rank)) for i in range(K)])
    return out


def _combine(base_logits_list, extra_list):
    return [[b + e for b, e in zip(bl, ex)]
            for bl, ex in zip(base_logits_list, extra_list)]


def _round_step(v, step):
    return math.floor(v / step + 0.5) * step if v >= 0 else -math.floor(-v / step + 0.5) * step


def quantize_per_row_4bit(w):
    """4-bit per-row quantisation, as in lesson 3.09: one scale per row."""
    qmax = 2 ** (4 - 1) - 1
    out, scales = [], []
    for row in w:
        step = max(abs(v) for v in row) / qmax
        scales.append(step)
        out.append([_round_step(v, step) for v in row])
    return out, scales


def trainable_params(rank):
    return rank * D + K * rank


def memory_bytes(base_bits, rank, n_scales=0):
    """Total stored bytes: base weights at base_bits, plus the FP32 scales
    a quantiser must store, plus the FP32 adapter weights."""
    base = (TOTAL_PARAMS * base_bits + 7) // 8 + 4 * n_scales
    adapter = trainable_params(rank) * 4 if rank else 0
    return base + adapter


def _prompting_logits(base_logits_list, xs, few_x, few_y):
    """Few-shot conditioning as a prototype correction. The strength beta
    is chosen on the few-shot set itself, never on the test set."""
    mus = []
    for c in range(K):
        pts = [x for x, y in zip(few_x, few_y) if y == c]
        mus.append([sum(p[j] for p in pts) / len(pts) for j in range(D)])

    def apply(bl_list, xs_, beta):
        return [[bl[c] + beta * sum(x[j] * mus[c][j] for j in range(D))
                 for c in range(K)] for bl, x in zip(bl_list, xs_)]

    few_base = _base_logits(WORLD["w0"], few_x)
    best_beta, best_acc = BETAS[0], -1.0
    for beta in BETAS:
        acc = _accuracy(apply(few_base, few_x, beta), few_y)
        if acc > best_acc:
            best_beta, best_acc = beta, acc
    return apply(base_logits_list, xs, best_beta), best_beta


_CACHE = {}


def measure():
    if "m" in _CACHE:
        return _CACHE["m"]
    w0 = WORLD["w0"]
    train_x, train_y = WORLD["train"]
    test_x, test_y = WORLD["test"]
    few_x, few_y = WORLD["fewshot"]
    probe_x, probe_y = WORLD["probe"]
    base_train = _base_logits(w0, train_x)
    base_test = _base_logits(w0, test_x)
    base_probe = _base_logits(w0, probe_x)
    out = {}

    out["base"] = {"accuracy": _accuracy(base_test, test_y), "trainable": 0,
                   "memory_bytes": memory_bytes(32, 0),
                   "probe_accuracy": _accuracy(base_probe, probe_y)}

    prompt_test, beta = _prompting_logits(base_test, test_x, few_x, few_y)
    out["prompting"] = {"accuracy": _accuracy(prompt_test, test_y),
                        "trainable": 0, "memory_bytes": memory_bytes(32, 0),
                        "beta": beta}

    for rank in (1, 2, 4, 8):
        A, B = _train_adapters(base_train, train_x, train_y, rank)
        logits = _combine(base_test, _adapter_logits(A, B, test_x))
        entry = {"accuracy": _accuracy(logits, test_y),
                 "trainable": trainable_params(rank),
                 "memory_bytes": memory_bytes(32, rank)}
        if rank == 8:
            probe_logits = _combine(base_probe, _adapter_logits(A, B, probe_x))
            entry["probe_accuracy"] = _accuracy(probe_logits, probe_y)
        out["lora-%d" % rank] = entry

    w_q, scales = quantize_per_row_4bit(w0)
    q_train = _base_logits(w_q, train_x)
    q_test = _base_logits(w_q, test_x)
    out["quantised-base"] = {"accuracy": _accuracy(q_test, test_y),
                             "trainable": 0,
                             "memory_bytes": memory_bytes(4, 0, n_scales=len(scales))}
    A, B = _train_adapters(q_train, train_x, train_y, 8)
    logits = _combine(q_test, _adapter_logits(A, B, test_x))
    out["qlora-8"] = {"accuracy": _accuracy(logits, test_y),
                      "trainable": trainable_params(8),
                      "memory_bytes": memory_bytes(4, 8, n_scales=len(scales))}

    A, B = _train_adapters(base_train, train_x, train_y, K)
    logits = _combine(base_test, _adapter_logits(A, B, test_x))
    out["ceiling"] = {"accuracy": _accuracy(logits, test_y),
                      "trainable": TOTAL_PARAMS,
                      "memory_bytes": memory_bytes(32, 0)}
    out["total_params"] = TOTAL_PARAMS
    out["true_rank"] = TRUE_RANK
    _CACHE["m"] = out
    return out


if __name__ == "__main__":
    m = measure()
    for k in ("base", "prompting", "lora-1", "lora-2", "lora-4", "lora-8",
              "quantised-base", "qlora-8", "ceiling"):
        print(k, m[k])
