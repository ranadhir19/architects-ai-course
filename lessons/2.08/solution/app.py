"""app@1.0.0 — Serving with FastAPI: the Knowledge
Service of 2.07 behind a versioned, streaming HTTP API
(lesson 2.08 solution).

Three serving ideas, each enforced by the exercise
harness (../exercise/api_harness.py):

  statelessness   the app keeps NO per-request mutable
      state. There is no answer cache, no session, no
      "last asker" — every request carries its own
      (query, tenant, role) and is answered from those
      alone, so interleaved requests from two tenants
      can never contaminate each other. The one shared
      object is the retrieval service itself (corpus +
      index), which is infrastructure: it is built once
      and only read while serving. A cache keyed by
      query alone would be state that forgets WHO asked
      — the exercise's found candidate has one, and it
      hands tenant-b tenant-a's cached refund window.
  versioning      /v1/ask is FROZEN: its response shape
      {answer, citations, abstained, top_score, version}
      never gains or loses a field. /v2/ask answers the
      same request with the same fields PLUS provenance
      — the ranked chunks behind the answer, with their
      scores, tenants and minimum roles. New capability
      arrives additively, on a new version; old clients
      keep parsing v1 forever.
  streaming       /v1/ask/stream returns a
      StreamingResponse that yields the answer
      sentence-by-sentence (core.stream_sentences): the
      first sentence reaches the client while the rest
      of the evidence is still being yielded, instead of
      the client waiting for one whole body. Chunks are
      paced (STREAM_PACE_S) so a client can render
      incrementally — and so first-chunk latency is a
      measurable property of the endpoint, not a
      transport artefact.

Endpoints:
  GET  /health          {"status": "ok", "version": "v1"}
  POST /v1/ask          {query, tenant, role} ->
                        {answer, citations, abstained,
                         top_score, version: "v1"}
  POST /v2/ask          same request -> the v1 fields,
                        plus provenance, version: "v2"
  POST /v1/ask/stream   same request -> text/plain
                        stream, one sentence per chunk
  POST /v1/search       same request -> {results:
                        [{chunk_id, score}], version} —
                        retrieval only, no answer
                        composition: the fast endpoint,
                        with its own, lower latency
                        budget (see load_test.py).

Run it for real with:  uvicorn app:app
The lesson's driver (run_api.py) exercises it through
FastAPI's TestClient instead — same app, no socket.
"""

import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

import core as _core

STREAM_PACE_S = 0.10  # render pacing between streamed sentences


class AskRequest(BaseModel):
    query: str
    tenant: str
    role: str


def create_app(service=None):
    """Build the FastAPI app around `service` (default:
    2.07's TenantService via core.get_service())."""
    svc = service if service is not None else _core.get_service()
    app = FastAPI(title="Knowledge Service", version="1.0.0")

    @app.get("/health")
    def health():
        return {"status": "ok", "version": "v1"}

    def _ask(req):
        return svc.answer(req.query, req.tenant, req.role)

    @app.post("/v1/ask")
    def ask_v1(req: AskRequest):
        res = _ask(req)
        return {"answer": res["answer"],
                "citations": res["citations"],
                "abstained": res["abstained"],
                "top_score": res["top_score"],
                "version": "v1"}

    @app.post("/v2/ask")
    def ask_v2(req: AskRequest):
        res = _ask(req)
        ranked = svc.retrieve(req.query, req.tenant, req.role)
        provenance = [{"chunk_id": cid, "score": score,
                       "tenant": svc.meta[cid][0],
                       "min_role": svc.meta[cid][1]}
                      for cid, score in ranked]
        return {"answer": res["answer"],
                "citations": res["citations"],
                "abstained": res["abstained"],
                "top_score": res["top_score"],
                "provenance": provenance,
                "version": "v2"}

    @app.post("/v1/ask/stream")
    def ask_stream(req: AskRequest):
        def gen():
            sentences = _core.stream_sentences(
                svc, req.query, req.tenant, req.role)
            for i, sent in enumerate(sentences):
                if i:
                    time.sleep(STREAM_PACE_S)
                yield sent + " "
        return StreamingResponse(gen(), media_type="text/plain")

    @app.post("/v1/search")
    def search(req: AskRequest):
        ranked = svc.retrieve(req.query, req.tenant, req.role)
        return {"results": [{"chunk_id": cid, "score": score}
                            for cid, score in ranked],
                "version": "v1"}

    return app


app = create_app()
