"""vector_index@1.0.0 — exact search, approximate search, and
the measured distance between them (lesson 2.03 solution).

Two indexes over the same vectors, one contract:

  BruteForceIndex   every query scored against every vector.
                    Exact by construction: its top-k IS the
                    ground truth recall is measured against.
  IVFIndex          inverted-file index. At build time the
                    vectors are partitioned into clusters
                    (deterministic k-means: evenly spaced seeds,
                    fixed iterations, no randomness). A query
                    scores the cluster centroids, then searches
                    only the nprobe nearest clusters. Vectors in
                    unprobed clusters are never scored — that is
                    where the speed comes from, and where the
                    recall goes.

recall@k(query) = |ANN top-k intersect brute top-k| / k,
averaged over the query set. An index that cannot state its
recall has not been measured; a latency figure without the
recall it was bought at is marketing.
"""

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "2.01", "solution"))

import embeddings as _emb


def _cosine(a, b):
    return sum(x * y for x, y in zip(a, b))


class BruteForceIndex:
    name = "brute"

    def __init__(self, embedder, items):
        self.embedder = embedder
        self.ids = [i for i, _t, _x in items]
        self.vecs = [embedder.vector(x) for _i, _t, x in items]

    def search(self, query, top=10):
        qv = self.embedder.vector(query)
        scored = [(self.ids[i], _cosine(qv, v))
                  for i, v in enumerate(self.vecs)]
        scored.sort(key=lambda p: (-p[1], p[0]))
        return scored[:top]


def _centroid(vecs):
    dim = len(vecs[0])
    c = [0.0] * dim
    for v in vecs:
        for i, x in enumerate(v):
            c[i] += x
    n = len(vecs) or 1
    c = [x / n for x in c]
    norm = math.sqrt(sum(x * x for x in c)) or 1.0
    return [x / norm for x in c]


class IVFIndex:
    name = "ivf"

    def __init__(self, embedder, items, n_clusters=24, nprobe=3,
                 iters=12):
        self.embedder = embedder
        self.n_clusters = n_clusters
        self.nprobe = nprobe
        ids = [i for i, _t, _x in items]
        vecs = [embedder.vector(x) for _i, _t, x in items]
        n_clusters = min(n_clusters, len(vecs))
        self.n_clusters = n_clusters
        step = max(1, len(vecs) // n_clusters)
        centroids = [vecs[i * step] for i in range(n_clusters)]
        assign = [0] * len(vecs)
        for _ in range(iters):
            for j, v in enumerate(vecs):
                assign[j] = max(range(n_clusters),
                                key=lambda c: _cosine(v, centroids[c]))
            for c in range(n_clusters):
                members = [vecs[j] for j in range(len(vecs))
                           if assign[j] == c]
                if members:
                    centroids[c] = _centroid(members)
        self.centroids = centroids
        self.buckets = {}
        for j, cid in enumerate(assign):
            self.buckets.setdefault(cid, []).append((ids[j], vecs[j]))

    def search(self, query, top=10):
        qv = self.embedder.vector(query)
        order = sorted(range(len(self.centroids)),
                       key=lambda c: (-_cosine(qv, self.centroids[c]), c))
        scored = []
        for c in order[:self.nprobe]:
            for doc_id, v in self.buckets.get(c, []):
                scored.append((doc_id, _cosine(qv, v)))
        scored.sort(key=lambda p: (-p[1], p[0]))
        return scored[:top]


def recall_at_k(brute, ann, queries, k=10):
    vals = []
    for _qid, query, _topic in queries:
        truth = {d for d, _s in brute.search(query, top=k)}
        got = {d for d, _s in ann.search(query, top=k)}
        vals.append(len(truth & got) / k)
    return sum(vals) / len(vals) if vals else 0.0
