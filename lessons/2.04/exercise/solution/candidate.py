"""The exercise solution: the lesson's shipped pipeline.

Fusion plus the reranking stage. On the hard set the full
pipeline scores MRR@10 0.7778 against the vector stage's
0.6903 — the margin the bar demands comes from the reranker,
not the fusion: fusion alone scores 0.7111, because the two
retrievers are both lexical and their top-10 sets agree
everywhere, so there is little to arbitrate. The reranker's
evidence differs (soft term matching, adjacent phrases), so
its reordering differs — it lifts the paraphrase query h06
from rank 5 to rank 1, and it also hands h07 back to the
escalation-matrix document, whose text contains the exact
phrase the bonus rewards. Both directions are in the
measured report; the defence is the itemisation, not the
headline.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "solution"))

import hybrid as _hy

CONFIG = {"pool": 10, "rrf_k": 60, "rerank": True}


def build(embedder, items):
    return _hy.HybridSearch(embedder, items, **CONFIG)
