"""The Knowledge Service hybrid search — STARTER.

Fill in the four stages. The contract (from the lesson):

  BM25Index(items, k1=1.5, b=0.75)
      search(query, top=10) -> [(chunk_id, score), ...]
      score = sum over query terms of
          idf(t) * f * (k1 + 1) / (f + k1 * (1 - b + b * dl / avgdl))
      with idf(t) = ln(1 + (N - df + 0.5) / (df + 0.5)).
      Term frequency saturates; length is normalised; rare
      terms weigh more.

  reciprocal_rank_fusion(rankings, k=60)
      Each ranking votes 1 / (k + rank) per chunk; return the
      summed votes sorted by (-score, chunk_id). Ranks are
      comparable even when the stages' scores are not.

  Reranker(items)
      score(query, chunk_id): idf-weighted coverage of the
      query's distinct terms — exact matches at full idf
      weight, soft matches (character-trigram Dice at least
      0.5 against some chunk term) at that fraction — plus
      0.25 * (idf(a) + idf(b)) for each query bigram (a, b)
      appearing adjacently in the chunk; all divided by the
      query's total idf weight.
      rerank(query, pool): re-score the pool, sort by
      (-score, pool position, chunk_id).

  HybridSearch(embedder, items, pool=10, rrf_k=60, rerank=True)
      search(query, top=10): vector top-pool and BM25
      top-pool fused, truncated to the pool, reranked when
      rerank is on.

Compare your numbers against the lesson's measured report
(run ../solution/run_hybrid.py): on the hard set the full
hybrid holds MRR@10 at or above 0.75, beats the vector stage
alone by at least 0.05, and keeps the five probe questions
at 5/5.
"""

import math
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "2.01", "solution"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "2.03", "solution"))

import embeddings as _emb
import vector_index as _vi

tokenise = _emb.tokenise


class BM25Index:
    name = "bm25"

    def __init__(self, items, k1=1.5, b=0.75):
        # TODO 1: tokenise the items; store per-chunk term
        # counts and lengths, the mean length, and idf.
        raise NotImplementedError

    def search(self, query, top=10):
        # TODO 2: score every chunk with the BM25 sum, sort by
        # (-score, id), return the first `top`.
        raise NotImplementedError


def reciprocal_rank_fusion(rankings, k=60):
    # TODO 3: sum 1 / (k + rank) over both rankings, sort by
    # (-score, id).
    raise NotImplementedError


def _trigrams(word):
    if len(word) < 3:
        return {word}
    return {word[i:i + 3] for i in range(len(word) - 2)}


def _dice(a, b):
    ta, tb = _trigrams(a), _trigrams(b)
    if not ta or not tb:
        return 0.0
    return 2.0 * len(ta & tb) / (len(ta) + len(tb))


class Reranker:
    SOFT_BAR = 0.5
    PHRASE_WEIGHT = 0.25

    def __init__(self, items):
        # TODO 4: store per-chunk tokens and the idf table
        # (ln((1 + N) / (1 + df)) + 1, as in 2.01).
        raise NotImplementedError

    def score(self, query, cid):
        # TODO 5: idf-weighted coverage with soft matching,
        # plus the adjacent-bigram bonus, normalised by the
        # query's total idf weight.
        raise NotImplementedError

    def rerank(self, query, pool):
        # TODO 6: re-score the pool; sort by (-score, pool
        # position, id).
        raise NotImplementedError


class HybridSearch:
    name = "hybrid"

    def __init__(self, embedder, items, pool=10, rrf_k=60, rerank=True):
        # TODO 7: build the vector stage (2.03's exact index),
        # the BM25 stage and the reranker; store the config.
        raise NotImplementedError

    def search(self, query, top=10):
        # TODO 8: fuse the two stages' top-pool lists,
        # truncate to the pool, rerank if enabled, return the
        # first `top`.
        raise NotImplementedError
