"""Exercise solution candidate for AIE 3.09: per-row INT8 and INT4, with the
global-scale INT4 kept as the measured failure."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "solution"))
from quant_lab import measure  # noqa

def evaluate():
    return measure()
