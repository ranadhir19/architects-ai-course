"""embeddings@1.0.0 — vectors as meaning-coordinates, built by hand.

No model, no network, no dependency: a document becomes a
TF-IDF vector over the corpus vocabulary, so every number in
the lesson can be recomputed with a pencil. A production
embedding model learns its coordinates from data; the
geometry the lesson teaches — direction as meaning, cosine
as similarity, nearest neighbour as retrieval — is identical,
and here it is inspectable end to end.

Definitions (the whiteboard, as code):
  tokenise   lower-case, split on non-letters, drop stopwords
  tf(t, d)   count(t in d) / len(d)
  idf(t)     ln((1 + N) / (1 + df(t))) + 1     (smoothed)
  vector(d)  tf * idf per vocabulary term, L2-normalised
  cosine     dot product of two normalised vectors
"""

import math
import re
from collections import Counter

STOPWORDS = frozenset(
    "a an the is are was were be been of to in on for and or "
    "it its this that with after before within every each "
    "do does can cannot i my me we you he she they them "
    "his her their our your as at by from into then than so "
    "such when what who how long".split()
)


def tokenise(text):
    return [t for t in re.findall(r"[a-z]+", text.lower())
            if t not in STOPWORDS]


class Embedder:
    def __init__(self, docs):
        self.vocab = sorted({t for _, _, body in docs
                             for t in tokenise(body)})
        self.index = {t: i for i, t in enumerate(self.vocab)}
        n = len(docs)
        df = Counter()
        for _, _, body in docs:
            for t in set(tokenise(body)):
                df[t] += 1
        self.idf = {t: math.log((1 + n) / (1 + df[t])) + 1.0
                    for t in self.vocab}

    def vector(self, text):
        counts = Counter(tokenise(text))
        vec = [0.0] * len(self.vocab)
        total = sum(counts.values()) or 1
        for t, c in counts.items():
            if t in self.index:
                vec[self.index[t]] = (c / total) * self.idf[t]
        norm = math.sqrt(sum(v * v for v in vec)) or 1.0
        return [v / norm for v in vec]


def cosine(a, b):
    return sum(x * y for x, y in zip(a, b))


def search(embedder, doc_vectors, query, top=3):
    qv = embedder.vector(query)
    scored = [(doc_id, cosine(qv, vec))
              for doc_id, vec in doc_vectors]
    scored.sort(key=lambda pair: (-pair[1], pair[0]))
    return scored[:top]


def embed_corpus(embedder, docs):
    return [(doc_id, embedder.vector(body))
            for doc_id, _, body in docs]
