"""The exercise solution: the lesson's shipped configuration.

n_clusters=24, nprobe=3 — the point on the measured trade-off
curve (run_index.py) where recall@10 first clears 0.90 while
the median query latency stays at or below half of brute
force. nprobe=1 and nprobe=2 are faster and drop neighbours
the bar does not allow dropping; nprobe=4 and above buy
recall the bar does not need with latency it forbids. The
defence is the curve, not the point: any configuration on
the measured curve that meets both bars passes this exercise.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "solution"))

import vector_index as _vi

CONFIG = {"n_clusters": 24, "nprobe": 3}


def build(embedder, items):
    return _vi.IVFIndex(embedder, items, **CONFIG)
