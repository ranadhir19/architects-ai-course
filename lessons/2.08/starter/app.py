"""The Knowledge Service API — STARTER.

Serve 2.07's permission-aware TenantService over HTTP.
The retrieval core is finished (../solution/core.py
wraps it, unchanged); what is missing is the serving
layer. This starter wires exactly one route:

  POST /v1/ask   {query, tenant, role} ->
                 {answer, citations, abstained,
                  top_score, version: "v1"}

The contract (from the lesson):

  GET  /health          -> {"status": "ok",
                            "version": "v1"}
  POST /v2/ask          the v1 response PLUS an
                        additive provenance field (the
                        ranked chunks behind the answer,
                        with scores / tenant / min_role),
                        version "v2". v1's shape must
                        not change — that is what makes
                        it a version and not an edit.
  POST /v1/ask/stream   a StreamingResponse yielding
                        the answer sentence-by-sentence
                        (core.stream_sentences), first
                        chunk first — never one yield
                        of the whole body.
  POST /v1/search       retrieval only: {results:
                        [{chunk_id, score}], version}.
                        It does strictly less work than
                        /v1/ask and is held to a lower
                        latency budget for it.

And the rule underneath all of it: STATELESS. No
answer cache, no per-request globals — a cache keyed
by query alone serves tenant-a's answer to tenant-b,
and the exercise harness's isolation bar exists to
catch exactly that.

Compare against the lesson's measured report
(run ../solution/run_api.py) and the budgets in
../solution/load_test.py.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "solution"))

from fastapi import FastAPI
from pydantic import BaseModel

import core as _core


class AskRequest(BaseModel):
    query: str
    tenant: str
    role: str


def create_app(service=None):
    svc = service if service is not None else _core.get_service()
    app = FastAPI(title="Knowledge Service", version="1.0.0")

    @app.post("/v1/ask")
    def ask_v1(req: AskRequest):
        res = svc.answer(req.query, req.tenant, req.role)
        return {"answer": res["answer"],
                "citations": res["citations"],
                "abstained": res["abstained"],
                "top_score": res["top_score"],
                "version": "v1"}

    # TODO 1: GET /health -> {"status": "ok", "version": "v1"}
    # TODO 2: POST /v2/ask — v1's fields, plus provenance,
    #         version "v2". Do not touch /v1/ask's shape.
    # TODO 3: POST /v1/ask/stream — StreamingResponse over
    #         core.stream_sentences(svc, ...), one yield
    #         per sentence.
    # TODO 4: POST /v1/search — svc.retrieve(...) shaped
    #         as {results: [{chunk_id, score}], version}.

    return app


app = create_app()
