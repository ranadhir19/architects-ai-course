"""A found hybrid candidate — fused, shipped, and stopped there.

Two retrievers, reciprocal rank fusion, a confident launch
note. Nobody built the reranking stage, so the pipeline
arbitrates between its two stages and then stops: whatever
order fusion leaves is the order the user reads. The harness
knows what that costs on the hard set.

Interface the harness expects:
  CONFIG              dict with pool, rrf_k and rerank
  build(embedder, items) -> a searcher with .search(query, top)
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "solution"))

import hybrid as _hy

CONFIG = {"pool": 10, "rrf_k": 60, "rerank": False}


def build(embedder, items):
    return _hy.HybridSearch(embedder, items, **CONFIG)
