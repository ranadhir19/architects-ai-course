"""The Knowledge Service vector index — STARTER.

Fill in the two indexes. The contract (from the lesson):

  BruteForceIndex(embedder, items)
      search(query, top=10) -> [(chunk_id, score), ...]
      Every vector scored; exact by construction.

  IVFIndex(embedder, items, n_clusters=24, nprobe=3, iters=12)
      Build: partition the vectors into n_clusters clusters
      (deterministic k-means — evenly spaced seeds, fixed
      iterations, no randomness, or two runs disagree).
      Search: score the centroids, search only the nprobe
      nearest clusters. Unprobed clusters are never scored.

  recall_at_k(brute, ann, queries, k=10)
      Mean over queries of |ANN top-k intersect brute top-k| / k.

Compare your numbers against the lesson's measured report
(run ../solution/run_index.py): the shipped configuration
holds recall@10 at or above 0.90 while its median query
latency is at most half of brute force's, and both indexes
answer the Knowledge Service probes identically.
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
        # TODO 1: store the ids and one embedded vector per item.
        raise NotImplementedError

    def search(self, query, top=10):
        # TODO 2: score every vector, sort by (-score, id),
        # return the first `top`.
        raise NotImplementedError


class IVFIndex:
    name = "ivf"

    def __init__(self, embedder, items, n_clusters=24, nprobe=3,
                 iters=12):
        # TODO 3: embed the items, seed n_clusters centroids from
        # evenly spaced vectors, run `iters` rounds of
        # assign-to-nearest-centroid + recompute-centroid, and
        # store the buckets (cluster id -> [(chunk_id, vector)]).
        raise NotImplementedError

    def search(self, query, top=10):
        # TODO 4: rank the centroids against the query vector,
        # score only the buckets of the nprobe nearest, sort by
        # (-score, id), return the first `top`.
        raise NotImplementedError


def recall_at_k(brute, ann, queries, k=10):
    # TODO 5: for each query, the fraction of the brute top-k
    # ids that also appear in the ANN top-k; return the mean.
    raise NotImplementedError
