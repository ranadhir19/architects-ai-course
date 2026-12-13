# Lesson 2.08 — Serving with FastAPI

Phase 2 (Knowledge Service), Lesson 8 of 14.

## Summary

2.07 built a permission-aware Knowledge Service and
proved, with a leak test, that it respects who is
asking. This lesson puts that service behind an HTTP
API — and discovers that serving has its own defect
classes, none of which the retrieval core can protect
against: state that forgets who asked, a versioning
edit that breaks old clients, a "stream" that is
really a download, and latency that only appears when
requests overlap.

The shipped app is stateless. There is no answer
cache, no session, no per-request global: every
request carries its own (query, tenant, role) and is
answered from those alone, so interleaved requests
from two tenants cannot contaminate each other. The
one shared object is the retrieval service itself —
corpus and index, built once and only read while
serving. That distinction is the lesson: shared
infrastructure is fine; shared request state is where
multi-tenancy goes to die.

The API is versioned by addition. `/v1/ask` is frozen
— `{answer, citations, abstained, top_score, version}`
forever — and `/v2/ask` answers the same request with
the same fields plus `provenance`, the ranked chunks
behind the answer with their scores, tenants and
minimum roles. Old clients keep parsing v1; new
capability arrives on a new version, never as an edit
to a shape someone already depends on.

`/v1/ask/stream` streams the answer sentence by
sentence — the answer's sentences first, then the
remaining sentences of the cited chunks — with the
first chunk reaching the client while the rest is
still being produced. And `/v1/search` exposes
retrieval alone, no answer composition, under its own
lower latency budget: an endpoint's budget is a claim
about the work it does.

The budgets were set from measurement, not
aspiration: the load script (64 requests — sequential
and concurrent phases, every request a distinct query
so a cache cannot turn the load test into a cache
test) measured the shipped app's concurrent p95 at
212–693 ms for `/v1/ask` and 211–515 ms for
`/v1/search` across runs on the build host, and the
budgets sit at roughly three times that: 2000 ms and
1500 ms. Headroom for host jitter — and far too
little for a candidate that serialises generation
behind a lock, whose concurrent ask p95 measures
over 3700 ms.

Setup: `pip install -r requirements.txt` (fastapi,
uvicorn, httpx). The driver and harness exercise the
app through FastAPI's TestClient — the real app and
routes, no socket; `uvicorn app:app` serves it for
real from `solution/`.

## What was built

- `core.py` — a thin wrapper instantiating 2.07's
  TenantService, imported unchanged, plus the
  sentence stream for streamed answers.
- `app.py` — the FastAPI app: `/health`, frozen
  `/v1/ask`, additive `/v2/ask`, `/v1/ask/stream`,
  and `/v1/search`.
- `load_test.py` — the load script: per-endpoint
  p50/p95/max over sequential and concurrent phases,
  and the two budget verdicts.
- `run_api.py` — the measured report: probes,
  versions, streaming chunk timings, load
  (`--app found` runs the exercise's broken candidate
  through the same report).

## The exercise

Take the found candidate API — query-only answer
cache, a global lock with a 0.30 s sleep inside ask,
a stream that yields once, and no search endpoint —
past five bars: versioning, streaming (at least 3
chunks, first chunk by half the stream's total time),
stateless isolation across interleaved tenants, and
both latency budgets under concurrent load. It
currently passes only versioning. See
`exercise/README.md`.

## Next

The Knowledge Service is now served: permission-aware
retrieval behind a stateless, versioned, streaming
API, with latency budgets it measurably keeps. The
remaining Phase 2 lessons build on this served
service.
