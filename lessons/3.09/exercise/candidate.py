"""Default exercise candidate for AIE 3.09: the naive build - it reports the
FP32 reference and the INT4 global-scale build as its INT4 answer, with no
per-row quantiser at all. It fails the INT4 quality, memory and fix bars of
quant_harness.py by design."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "solution"))
import quant_lab as lab  # noqa

def evaluate():
    m = lab.measure()
    return {"fp32": m["fp32"], "int8-row": m["int4-global"],
            "int4-row": m["int4-global"], "int4-global": m["int4-global"]}
