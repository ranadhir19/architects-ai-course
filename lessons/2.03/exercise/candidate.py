"""A found index candidate — fast, confident, and unmeasured.

An IVF index someone tuned by feel: many clusters, one probe.
It answers quickly. Nobody ever ran it against brute force,
so nobody knows what it drops. The harness knows.

Interface the harness expects:
  CONFIG              dict with n_clusters and nprobe
  build(items)        -> an index object with .search(query, top)
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "solution"))

import vector_index as _vi

CONFIG = {"n_clusters": 48, "nprobe": 1}


def build(embedder, items):
    return _vi.IVFIndex(embedder, items, **CONFIG)
