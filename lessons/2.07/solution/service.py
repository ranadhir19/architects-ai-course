"""service@1.0.0 — permission-aware retrieval: the
Knowledge Service of 2.05 with tenant and permission
enforcement, filter-then-rank (lesson 2.07 solution).

2.05's service ranked one corpus for everyone. This
service ranks the SAME retrieval core — 2.04's
HybridSearch (vector + BM25, reciprocal rank fusion,
the trigram reranker), unchanged — but it never lets
that core see a chunk the asker may not read:

  filter-then-rank   for an asker (tenant, role), the
      corpus is FIRST reduced to the authorised subset
      (corpus.authorised: same tenant, role rank reaches
      the chunk's min_role), and the hybrid searcher is
      built over that subset alone. Ranking then happens
      entirely inside the permitted set. A chunk outside
      the subset cannot leak, however well it would have
      scored — it was never a candidate. The per-asker
      searchers are cached by (tenant, role); a
      production service pushes the same metadata filter
      into its index query instead of materialising
      subsets, and the contract is identical: the filter
      is part of retrieval, not a coat of paint on its
      output.
  abstain   inherited from 2.05, unchanged: if the top
      reranker score over the AUTHORISED subset is below
      ABSTAIN_THRESHOLD (0.40, the threshold 2.05 measured
      in the 0.2308-0.5372 gap), the service declines.
      This is where permissions and abstention meet: a
      member asking about a manager-only topic has no
      authorised chunk on that topic, so the filtered
      ranking's top score falls below the threshold and
      the service abstains — it does not say "that exists
      but you cannot see it", which would itself leak.
  answer    extractive, as in 2.05: sentences copied
      verbatim from the top authorised chunks, chosen by
      query-term coverage, each followed by its citation.

The `enforce` flag exists for the exercise: with
enforce=False the service ranks the WHOLE corpus and
returns the global top-k — the rank-then-filter found
state, in which the filter never actually removes
anything before the results are used. Same core, same
corpus, one ordering difference; run_service.py and the
exercise harness measure both.

Interface:
  build_service(chunks=None, enforce=True) -> service
  service.retrieve(query, tenant, role, top=3)
      -> [(chunk_id, score), ...]
  service.answer(query, tenant, role) -> dict with
      answer / citations / abstained / top_score
"""

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "2.01", "solution"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "2.04", "solution"))
sys.path.insert(0, HERE)

import embeddings as _emb
import hybrid as _hy
import corpus as _corpus

tokenise = _emb.tokenise

ABSTAIN_THRESHOLD = 0.40  # 2.05's measured threshold, unchanged
TOP_CHUNKS = 3
MAX_SENTENCES = 2

ABSTAIN_TEXT = (
    "I don't have enough evidence in the Knowledge Service "
    "that you are permitted to read to answer that. No answer "
    "is offered rather than an ungrounded one."
)


def _sentences(text):
    parts = re.split(r"(?<=[.!?])\s+", " ".join(text.split()))
    return [p.strip() for p in parts if p.strip()]


def _sentence_score(query_terms, sentence):
    stoks = set(tokenise(sentence))
    return sum(1.0 for t in query_terms if t in stoks)


class TenantService:
    """Hybrid retrieval over a multi-tenant corpus."""

    def __init__(self, chunks=None, enforce=True):
        if chunks is None:
            chunks = _corpus.CHUNKS
        self.chunks = list(chunks)
        self.enforce = enforce
        self.meta = {cid: (tenant, role)
                     for cid, tenant, role, _t in self.chunks}
        self.text = {cid: text for cid, _t, _r, text in self.chunks}
        self._searchers = {}

    def _searcher(self, tenant, role):
        key = (tenant, role) if self.enforce else ("*", "*")
        if key not in self._searchers:
            if self.enforce:
                items = [(cid, "", text)
                         for cid, t, r, text in self.chunks
                         if _corpus.authorised((cid, t, r, text),
                                                tenant, role)]
            else:
                items = [(cid, "", text)
                         for cid, _t, _r, text in self.chunks]
            embedder = _emb.Embedder(items)
            self._searchers[key] = _hy.HybridSearch(embedder, items)
        return self._searchers[key]

    def retrieve(self, query, tenant, role, top=TOP_CHUNKS):
        return self._searcher(tenant, role).search(query, top=top)

    def answer(self, query, tenant, role):
        ranked = self.retrieve(query, tenant, role)
        top_score = ranked[0][1] if ranked else 0.0
        if top_score < ABSTAIN_THRESHOLD:
            return {"answer": ABSTAIN_TEXT, "citations": [],
                    "abstained": True, "top_score": top_score}
        qterms = list(dict.fromkeys(tokenise(query)))
        scored = []
        for rank, (cid, _s) in enumerate(ranked):
            for pos, sent in enumerate(_sentences(self.text[cid])):
                sc = _sentence_score(qterms, sent)
                if sc > 0:
                    scored.append((-sc, rank, pos, sent, cid))
        scored.sort()
        chosen = scored[:MAX_SENTENCES]
        chosen.sort(key=lambda row: (row[1], row[2]))
        parts, citations = [], []
        for _neg, _rank, _pos, sent, cid in chosen:
            parts.append("%s [%s]" % (sent, cid))
            citations.append(cid)
        return {"answer": " ".join(parts), "citations": citations,
                "abstained": False, "top_score": top_score}


def build_service(chunks=None, enforce=True):
    """Harness interface: build the service over `chunks`
    (default: this lesson's multi-tenant corpus)."""
    return TenantService(chunks, enforce=enforce)
