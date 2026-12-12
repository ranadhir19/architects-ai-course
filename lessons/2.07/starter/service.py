"""The permission-aware Knowledge Service — STARTER.

Extend 2.05's service so retrieval respects who is
asking. The corpus (corpus.py, given in full) is
multi-tenant: every chunk carries a tenant and a
min_role. The FOUND state this starter models is the
one production systems actually ship by accident:

  rank-then-filter   one hybrid searcher over ALL
      sixteen chunks; retrieve() ranks globally and
      returns the top-k, and the permission check — if
      it happens at all — happens afterwards, on a list
      the answer stage has already consumed. Measured
      on the lesson's probes, this state returns 23
      cross-tenant and 13 cross-role leaked chunks in
      the top-3 across 16 probes.

The contract (from the lesson):

  build_service(chunks=None, enforce=True) -> service
  service.retrieve(query, tenant, role, top=3)
      -> [(chunk_id, score), ...] over AUTHORISED
      chunks only: filter the corpus with
      corpus.authorised BEFORE ranking — build the
      2.04 HybridSearch (unchanged) over the authorised
      subset, cache per (tenant, role).
  service.answer(query, tenant, role) -> dict with
      answer / citations / abstained / top_score:
      extractive sentences from the top authorised
      chunks (2.05's pattern), abstaining when the top
      authorised score is below ABSTAIN_THRESHOLD 0.40
      (2.05's measured threshold, unchanged).

Compare against the lesson's measured report
(run ../solution/run_service.py): shipped 0 cross-tenant
leaks, 0 cross-role leaks, authorised recall@3 8/8,
abstention 8/8 — and --service found for the broken
state's 23 / 13 / 8/8 / 2/8.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "2.01", "solution"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "2.04", "solution"))
sys.path.insert(0, HERE)

ABSTAIN_THRESHOLD = 0.40
TOP_CHUNKS = 3


class TenantService:
    def __init__(self, chunks=None, enforce=True):
        # TODO 1: store the corpus and its metadata
        # (tenant / min_role per chunk id); keep `enforce`
        # so the found state stays reproducible.
        raise NotImplementedError

    def retrieve(self, query, tenant, role, top=TOP_CHUNKS):
        # TODO 2: when enforcing, FIRST filter the corpus
        # to the asker's authorised subset, THEN rank that
        # subset with 2.04's HybridSearch. Ranking the
        # whole corpus and filtering the output is the
        # found defect — do not reproduce it here.
        raise NotImplementedError

    def answer(self, query, tenant, role):
        # TODO 3: abstain below ABSTAIN_THRESHOLD on the
        # authorised ranking; otherwise compose the
        # extractive, cited answer as in 2.05.
        raise NotImplementedError


def build_service(chunks=None, enforce=True):
    return TenantService(chunks, enforce=enforce)
