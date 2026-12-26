"""Default exercise candidate for AIE 3.12: the naive build -- it never
trains anything and reports the base policy's row for every method. It
fails the harness bars by design. (Computed from the base row only, so
it is cheap.)"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "solution"))
import preference_lab as lab  # noqa


def evaluate():
    w_ref = lab.WORLD["w_ref"]
    test = lab.WORLD["test"]
    acc = lab.pair_accuracy(w_ref, test)
    row = {"accuracy": acc}
    gen = {"accuracy": acc, "mean_length": 0.0, "proxy_reward": 0.0}
    return {"base": row, "rm": dict(row), "dpo-low": dict(row),
            "dpo": dict(row), "dpo-high": dict(row), "ceiling": dict(row),
            "rlhf-peak": dict(gen), "rlhf-late": dict(gen),
            "mitigated": dict(gen)}
