"""Starter for AIE 3.09. The lab data and the reference model are given
(imported from the solution module so the starter runs standalone); your
work is the two quantisers the lesson is about:
  quantize_per_row(weights, bits)  - one scale per row (TODO: stub returns
                                     the weights unchanged)
  quantize_global(weights, bits)   - one scale for the whole matrix (TODO)
Run ../exercise/quant_harness.py to measure your build."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "solution"))
import quant_lab as _lab
from quant_lab import W, BIASES, TASKS, LABELS, ROWS, COLS, NPARAMS, scores, decide, evaluate, memory_bytes  # noqa

def quantize_per_row(weights, bits):
    raise NotImplementedError("TODO: per-row scale = row max-abs / qmax; round each weight to the nearest step")

def quantize_global(weights, bits):
    raise NotImplementedError("TODO: single scale = matrix max-abs / qmax; round each weight to the nearest step")
