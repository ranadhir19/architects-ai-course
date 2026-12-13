# Starter 2.08 — Serving with FastAPI

Start from `app.py` in this folder: one route
(`/v1/ask`) is wired against the finished retrieval
core in `../solution/core.py`; the rest is TODOs.

Build, in order:

1. `GET /health` — `{"status": "ok", "version": "v1"}`.
2. `POST /v2/ask` — the v1 response plus an additive
   `provenance` field; v1's shape stays frozen.
3. `POST /v1/ask/stream` — a `StreamingResponse`
   yielding the answer sentence-by-sentence
   (`core.stream_sentences` gives you the sentences).
4. `POST /v1/search` — retrieval only, under the lower
   of the two latency budgets in
   `../solution/load_test.py`.

Throughout: no answer cache, no per-request globals.
The service is stateless; every request carries its
own tenant and role, and that is the whole of its
identity.

Reference points: the worked solution is
`../solution/app.py`, the measured driver is
`../solution/run_api.py`, and the bars your work is
judged by are `../exercise/api_harness.py`.

Setup: `pip install -r ../requirements.txt`
