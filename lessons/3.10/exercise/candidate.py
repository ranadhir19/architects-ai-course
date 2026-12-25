"""Default exercise candidate for AIE 3.10: the naive build - it reports the
traditional static-batch, contiguous-allocation server for every design, so
nothing improves and no tuning is done. It fails the harness bars by design."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "solution"))
import serving_lab as lab  # noqa

def evaluate():
    m = lab.measure()
    base = m["static-contiguous"]
    return {"static-contiguous": base, "continuous-paged": base,
            "continuous-contiguous": base, "sweep_best": None}
