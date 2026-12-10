"""hybrid@1.0.0 — keyword search, vector search, score fusion
and reranking, each stage measured against the last
(lesson 2.04 solution).

Four stages over the Knowledge Service's sixteen chunks
(2.03's corpus), one contract — search(query, top) returns
[(chunk_id, score), ...]:

  vector stage    2.03's exact index over 2.01's TF-IDF
                  vectors. (At scale this slot is 2.03's IVF
                  index — same contract, measured recall.)
  BM25Index       the keyword stage: term frequency saturated
                  (k1), document length normalised (b), rare
                  terms weighted by idf. It scores a different
                  sum than cosine does, so it disagrees with
                  the vector stage in different places.
  fusion          reciprocal rank fusion: each stage votes
                  1 / (k + rank); ranks are comparable even
                  when scores are not. Fusion can only
                  arbitrate — it cannot create a win neither
                  stage had, and it cannot fix a ranking both
                  stages got wrong the same way.
  Reranker        a second, closer look at the fused pool:
                  idf-weighted coverage of the query's terms,
                  soft matching (character-trigram Dice at
                  least 0.5 counts a term as covered, at that
                  fraction of its weight — deleting matches
                  deleted and deletion), and a bonus for query
                  bigrams that appear adjacently in the chunk.
                  A production reranker is a learned cross-
                  encoder scoring query and chunk jointly;
                  this is its inspectable analogue — a scorer
                  allowed evidence the retrievers ignore.

The measured story on the hard set (queries.py, re-derived
by validate.py check 18): the two retrievers' top-10 sets
are identical on every hard query — both are lexical, so
fusion arbitrates ordering only and moves MRR@10 from
0.6903 (vector) and 0.7111 (BM25) to 0.7111. The gain lives
in the reranker: 0.7778, top-1 8/12 against 7/12 for every
earlier stage, with the wins and the losses itemised per
query in run_hybrid.py. Hybrid is a pipeline, not a spell:
the stage that helps is the one whose evidence differs.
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
        self.ids = [i for i, _t, _x in items]
        self.toks = {i: tokenise(x) for i, _t, x in items}
        self.tf = {i: Counter(t) for i, t in self.toks.items()}
        self.dl = {i: len(t) for i, t in self.toks.items()}
        self.avgdl = sum(self.dl.values()) / len(self.dl) if self.dl else 1.0
        n = len(items)
        df = Counter()
        for toks in self.toks.values():
            for term in set(toks):
                df[term] += 1
        self.idf = {t: math.log(1.0 + (n - d + 0.5) / (d + 0.5))
                    for t, d in df.items()}
        self.k1 = k1
        self.b = b

    def search(self, query, top=10):
        q = tokenise(query)
        scored = []
        for cid in self.ids:
            s = 0.0
            for t in q:
                f = self.tf[cid].get(t, 0)
                if f:
                    denom = f + self.k1 * (
                        1.0 - self.b + self.b * self.dl[cid] / self.avgdl)
                    s += self.idf.get(t, 0.0) * f * (self.k1 + 1.0) / denom
            scored.append((cid, s))
        scored.sort(key=lambda p: (-p[1], p[0]))
        return scored[:top]


def reciprocal_rank_fusion(rankings, k=60):
    scores = Counter()
    for ranking in rankings:
        for rank, (cid, _s) in enumerate(ranking, 1):
            scores[cid] += 1.0 / (k + rank)
    return sorted(scores.items(), key=lambda p: (-p[1], p[0]))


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
    """Second-pass scorer over a candidate pool.

    score(chunk) = (idf-weighted query-term coverage, exact
    matches at full weight and soft matches at their Dice
    fraction, plus 0.25 * (idf(a) + idf(b)) for each query
    bigram (a, b) appearing adjacently in the chunk) divided
    by the query's total idf weight. Ties break by pool
    position: the fusion order is evidence too.
    """

    SOFT_BAR = 0.5
    PHRASE_WEIGHT = 0.25

    def __init__(self, items):
        self.toks = {i: tokenise(x) for i, _t, x in items}
        n = len(items)
        df = Counter()
        for toks in self.toks.values():
            for term in set(toks):
                df[term] += 1
        self.idf = {t: math.log((1.0 + n) / (1.0 + d)) + 1.0
                    for t, d in df.items()}

    def score(self, query, cid):
        q = list(dict.fromkeys(tokenise(query)))
        total = sum(self.idf.get(t, 1.0) for t in q) or 1.0
        ctoks = self.toks[cid]
        cset = set(ctoks)
        s = 0.0
        for t in q:
            if t in cset:
                s += self.idf.get(t, 1.0)
            else:
                best = max((_dice(t, u) for u in cset), default=0.0)
                if best >= self.SOFT_BAR:
                    s += self.idf.get(t, 1.0) * best
        qseq = tokenise(query)
        for a, b in zip(qseq, qseq[1:]):
            for i in range(len(ctoks) - 1):
                if ctoks[i] == a and ctoks[i + 1] == b:
                    s += self.PHRASE_WEIGHT * (
                        self.idf.get(a, 1.0) + self.idf.get(b, 1.0))
                    break
        return s / total

    def rerank(self, query, pool):
        scored = [(cid, self.score(query, cid), pos)
                  for pos, (cid, _s) in enumerate(pool)]
        scored.sort(key=lambda p: (-p[1], p[2], p[0]))
        return [(cid, sc) for cid, sc, _pos in scored]


class HybridSearch:
    name = "hybrid"

    def __init__(self, embedder, items, pool=10, rrf_k=60, rerank=True):
        self.vector = _vi.BruteForceIndex(embedder, items)
        self.bm25 = BM25Index(items)
        self.reranker = Reranker(items)
        self.pool = pool
        self.rrf_k = rrf_k
        self.use_rerank = rerank

    def search(self, query, top=10):
        fused = reciprocal_rank_fusion(
            [self.vector.search(query, top=self.pool),
             self.bm25.search(query, top=self.pool)],
            k=self.rrf_k)[:self.pool]
        if self.use_rerank:
            return self.reranker.rerank(query, fused)[:top]
        return fused[:top]
