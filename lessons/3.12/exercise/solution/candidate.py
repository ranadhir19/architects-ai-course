"""Exercise solution candidate for AIE 3.12: run the full lab and report
its measured rows in the harness's shape."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "..", "solution"))
import preference_lab as lab  # noqa


def evaluate():
    m = lab.measure()
    out = {}
    for k in ("base", "rm", "dpo-low", "dpo", "dpo-high", "ceiling"):
        out[k] = {"accuracy": m[k]["accuracy"]}
    for k in ("rlhf-peak", "rlhf-late", "mitigated"):
        out[k] = {"accuracy": m[k]["accuracy"],
                  "mean_length": m[k]["mean_length"],
                  "proxy_reward": m[k]["proxy_reward"]}
    return out
