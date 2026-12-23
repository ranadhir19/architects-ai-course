"""Default exercise candidate for AIE 3.08: the naive policy - every task to
the large tier, no cache. Correct, and far too expensive: it fails the cost
and cache bars of routing_harness.py by design."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "solution"))
from routing_lab import FULL, TRAPS, measure  # noqa

def evaluate():
    m = measure()
    return {"full": m["always-large"], "cached": m["always-large"],
            "traps_naive": m["traps-naive"], "traps_guarded": m["traps-naive"]}
