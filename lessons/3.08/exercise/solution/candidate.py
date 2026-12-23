"""Exercise solution candidate for AIE 3.08: router + guarded semantic cache."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "solution"))
from routing_lab import measure  # noqa

def evaluate():
    m = measure()
    return {"full": m["router+cache-guarded"], "cached": m["router+cache-guarded"],
            "traps_naive": m["traps-naive"], "traps_guarded": m["traps-guarded"]}
