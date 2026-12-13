"""core@1.0.0 — the Knowledge Service core for the API
layer (lesson 2.08 solution).

This module is deliberately THIN. The retrieval core is
2.07's permission-aware TenantService, imported unchanged
— the same way 2.07's service.py imports 2.04's hybrid
retriever unchanged. Serving is a new concern; retrieval
is not re-implemented for it:

  build_core()   instantiate 2.07's TenantService over
      2.07's multi-tenant corpus (filter-then-rank,
      enforce=True — the shipped configuration).
  get_service()  the one shared service instance. It is
      shared as INFRASTRUCTURE, not as request state: the
      service holds the corpus and per-(tenant, role)
      searchers built from it, and answer()/retrieve()
      keep every per-request value in locals. Sharing it
      across requests is exactly what a stateless service
      does with its index; caching ANSWERS per query
      would be request state, and is not done anywhere
      in this lesson's solution.
  stream_sentences()  the sentences a streaming response
      yields, in order: the answer's own sentences first
      (with their citations), then the remaining sentences
      of the cited chunks, so a normal answer streams as
      at least three sentence chunks — the answer, then
      the rest of its evidence.

Import note (the 2.07 pattern): 2.07's service.py does
`import corpus` expecting ITS corpus, while 2.01 also
has a corpus.py — so this module imports 2.07's corpus
FIRST, binding sys.modules['corpus'] to the right one
before service is imported.
"""

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "2.07", "solution"))

import corpus as _corpus207  # noqa: F401  (binds sys.modules first)
import service as _svc207

_service = None


def build_core():
    """A fresh 2.07 TenantService, shipped configuration."""
    return _svc207.build_service(enforce=True)


def get_service():
    """The shared service instance (index, not state)."""
    global _service
    if _service is None:
        _service = build_core()
    return _service


def _sentences(text):
    parts = re.split(r"(?<=[.!?])\s+", " ".join(text.split()))
    return [p.strip() for p in parts if p.strip()]


def stream_sentences(service, query, tenant, role):
    """The ordered sentence chunks for a streamed answer:
    the answer's sentences, then any further sentences
    from the chunks the answer cited (each re-cited), so
    the stream carries the answer first and the rest of
    its evidence after it."""
    result = service.answer(query, tenant, role)
    if result["abstained"]:
        return _sentences(result["answer"])
    owner = {}
    for cid in dict.fromkeys(result["citations"]):
        for sent in _sentences(service.text[cid]):
            owner.setdefault(sent, cid)
    bare = re.sub(r"\s*\[[^\]]+\]", "", result["answer"])
    answer_sentences = _sentences(bare)
    chunks = []
    for sent in answer_sentences:
        cid = owner.get(sent)
        chunks.append("%s [%s]" % (sent, cid) if cid else sent)
    seen = set(answer_sentences)
    for cid in dict.fromkeys(result["citations"]):
        for sent in _sentences(service.text[cid]):
            if sent not in seen:
                chunks.append("%s [%s]" % (sent, cid))
                seen.add(sent)
    return chunks
