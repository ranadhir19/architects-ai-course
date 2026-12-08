"""The worked solution: the shipped embeddings stack.

TF-IDF vectors, L2-normalised, cosine as the dot product of
unit vectors — ../solution/embeddings.py, wired to the three
harness bars.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__),
                                "..", "..", "solution"))
import corpus  # noqa: E402
import embeddings  # noqa: E402

EMB = embeddings.Embedder(corpus.DOCS)
VECS = embeddings.embed_corpus(EMB, corpus.DOCS)


def run_probes():
    return {qid: embeddings.search(EMB, VECS, q, top=1)[0][0]
            for qid, q, _ in corpus.QUERIES}


def word_order_cosine():
    return embeddings.cosine(
        EMB.vector("the supervisor reversed the refusal"),
        EMB.vector("the refusal reversed the supervisor"))


def negation_cosine():
    return embeddings.cosine(
        EMB.vector("a refund is available after payment"),
        EMB.vector("a refund is not available after payment"))
