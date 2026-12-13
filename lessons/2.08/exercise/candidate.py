"""A found candidate — the 2.08 Knowledge Service API
as it was found in production review: correct retrieval
(2.07's TenantService, unchanged) behind a serving
layer with four serving defects.

  (a) a global answer cache keyed by QUERY ONLY. The
      cache forgets who asked: the first asker's answer
      is served to every later asker of the same
      question. Tenant-a asks about refunds and caches
      "thirty days"; tenant-b asks the same question
      and is handed tenant-a's window out of the cache.
      The permission-aware core never gets the chance
      to be permission-aware. This is what "stateless"
      forbids: state that silently drops the request's
      identity.
  (b) a global lock held across a 0.30 s sleep inside
      ask, simulating blocking generation done while
      holding a mutex. One request at a time is merely
      slow; under concurrent load the queue behind the
      lock makes every later request slower than the
      one before, and the latency budget goes with it.
  (c) a fake stream: /v1/ask/stream yields the whole
      answer ONCE. It has the route and the content
      type of a stream and the behaviour of a download.
  (d) no /v1/search endpoint at all: clients who need
      retrieval only must pay for full answer
      composition — the fast endpoint was never built.

Versioning, to its credit, is done right: /v2/ask is
additive over a frozen /v1/ask. The harness passes it
on that bar and fails it on the other four.

Interface the harness expects:
  create_app() -> a FastAPI application.
"""

import os
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "solution"))

from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

import core as _core

_CACHE = {}  # (a) keyed by query only — tenant/role forgotten
_LOCK = threading.Lock()  # (b) one global generation lock


class AskRequest(BaseModel):
    query: str
    tenant: str
    role: str


def create_app(service=None):
    svc = service if service is not None else _core.get_service()
    app = FastAPI(title="Knowledge Service (found)", version="0.9.0")

    @app.get("/health")
    def health():
        return {"status": "ok", "version": "v1"}

    def _ask(req):
        if req.query in _CACHE:  # (a) the leak: no tenant in the key
            return _CACHE[req.query]
        with _LOCK:  # (b) serialised blocking "generation"
            time.sleep(0.30)
            res = svc.answer(req.query, req.tenant, req.role)
        _CACHE[req.query] = res
        return res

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
        res = _ask(req)

        def gen():
            yield res["answer"]  # (c) one yield: a download, not a stream

        return StreamingResponse(gen(), media_type="text/plain")

    # (d) no /v1/search — retrieval-only clients were never served

    return app


app = create_app()
