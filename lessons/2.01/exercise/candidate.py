"""The FOUND candidate: raw-count vectors and a dot product.

It looks like an embedding search and it demos well. It is
not one: without normalisation the longest document wins
every query it shares a word with, and without IDF the
commonest words shout loudest. The harness prices both
defects; the lesson's shipped stack (../solution/) is what
this candidate has to become.
"""

import re
from collections import Counter

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__),
                                "..", "solution"))
import corpus  # noqa: E402

STOP = frozenset("a an the is are of to in on for and or".split())


def _tokens(text):
    return [t for t in re.findall(r"[a-z]+", text.lower())
            if t not in STOP]


VOCAB = sorted({t for _, _, b in corpus.DOCS for t in _tokens(b)})


def _vec(text):
    counts = Counter(_tokens(text))
    return [float(counts.get(t, 0)) for t in VOCAB]


DOC_VECS = [(d, _vec(b)) for d, _, b in corpus.DOCS]


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def run_probes():
    out = {}
    for qid, query, _ in corpus.QUERIES:
        qv = _vec(query)
        scored = sorted(DOC_VECS, key=lambda p: -_dot(qv, p[1]))
        out[qid] = scored[0][0]
    return out


def word_order_cosine():
    a = _vec("the supervisor reversed the refusal")
    b = _vec("the refusal reversed the supervisor")
    return _dot(a, b)


def negation_cosine():
    a = _vec("a refund is available after payment")
    b = _vec("a refund is not available after payment")
    return _dot(a, b)
