"""The chunk corpus for lesson 2.03 — two sets, two jobs.

KS_CHUNKS: the Knowledge Service's real chunks — the output of
lesson 2.02's ingestion pipeline (sentence strategy, the 2.02
exercise's defended default) over the fifteen clean source
documents. Sixteen chunks. This is the correctness set: any
index built in this lesson must answer the five 2.01 probe
questions exactly as brute force does.

SCALE_CHUNKS: a deterministic scale corpus — 600 chunks
generated from the Service's own topic vocabulary with a fixed
seed, so every machine that runs this file builds the identical
corpus. Sixteen chunks cannot measure an index: brute force
over sixteen vectors is a handful of arithmetic, and recall
against it is trivially perfect. The scale corpus exists so
recall and latency are measured where they actually bite —
and the generator is in the open, so the corpus is an
instrument, not a claim about real documents.

QUERIES: 24 held-out queries generated from the same topic
vocabulary with a different seed. Ground truth for recall is
brute force over SCALE_CHUNKS, computed at run time — never
stored, never assumed.
"""

import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "2.02", "solution"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "2.01", "solution"))

import documents as _documents
import ingest as _ingest


def _ks_chunks():
    clean = [d[:4] for d in _documents.DOCS]
    chunks, _reports = _ingest.ingest(clean, "sentence")
    return [(c.chunk_id, c.doc_id, c.text) for c in chunks]


KS_CHUNKS = _ks_chunks()

TOPICS = {
    "refunds": ("refund payment customer window days method "
                "original charge reversed receipt amount policy "
                "request approved denied escalation supervisor").split(),
    "access": ("password login account locked reset token session "
               "expiry security verification device browser "
               "sign-in attempt blocked support").split(),
    "shipping": ("delivery parcel tracking carrier address depot "
                 "delayed shipment package label route customs "
                 "warehouse driver signature arrival").split(),
    "billing": ("invoice charge subscription plan renewal price "
                "discount tax receipt billing cycle payment "
                "card declined balance statement").split(),
    "data": ("export import records archive retention delete "
             "backup privacy consent storage format file "
             "download request compliance audit").split(),
    "service": ("outage status incident maintenance region latency "
                "uptime monitor alert engineer resolved degraded "
                "performance queue timeout error").split(),
}
FILLER = ("the service team record case note customer request "
          "update check review confirm process system").split()

SCALE_N = 600
QUERY_N = 24


def _make_text(rng, topic_words):
    n = rng.randint(40, 70)
    words = []
    for _ in range(n):
        r = rng.random()
        if r < 0.72:
            words.append(rng.choice(topic_words))
        elif r < 0.85:
            other = rng.choice(list(TOPICS.values()))
            words.append(rng.choice(other))
        else:
            words.append(rng.choice(FILLER))
    return " ".join(words)


def _scale_corpus():
    rng = random.Random(20203)
    topics = sorted(TOPICS)
    out = []
    for i in range(SCALE_N):
        topic = topics[i % len(topics)]
        out.append(("scale-%03d" % i, topic,
                    _make_text(rng, TOPICS[topic])))
    return out


def _queries():
    rng = random.Random(777)
    topics = sorted(TOPICS)
    out = []
    for i in range(QUERY_N):
        topic = topics[i % len(topics)]
        words = []
        for _ in range(rng.randint(6, 10)):
            words.append(rng.choice(TOPICS[topic]))
        out.append(("q%02d" % i, " ".join(words), topic))
    return out


SCALE_CHUNKS = _scale_corpus()
QUERIES = _queries()
