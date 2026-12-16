# Phase 2 Capstone — The Knowledge Service, Production-Reviewed

Phase 2 (Knowledge Service), Capstone.

## Summary

Fourteen lessons built the Knowledge Service one layer at a time:
embeddings, ingestion, indexing, hybrid retrieval, the assembled RAG
system, its eval harness, permission-aware multi-tenancy, serving,
workflows, orchestration, deployment with release gates, observability,
guardrails, and human approval flows. The capstone adds no fifteenth
feature. It does what a production review does: it holds the finished
service to a public rubric, all six areas at the same time, with every
number computed live by the review harness in `exercise/`.

## The rubric (all six must pass, at the same time)

1. **Retrieval quality (2.01–2.06).** Golden-set top-1 accuracy at or
   above 0.99. Reviewed build: 6 of 6, accuracy 1.0000.
2. **Leak tests (2.07).** Zero cross-tenant documents across every
   leak probe, however well the other tenant's text matches.
   Reviewed build: 0 leaks.
3. **Eval suite green (2.06).** The suite must still catch the planted
   regression — a retriever that ignores the query. Reviewed build:
   caught.
4. **Deployment gate (2.11).** The release gate blocks a below-bar
   eval report and allows a green one. Reviewed build: blocks and
   allows correctly.
5. **Trace completeness (2.12).** Every request trace carries all
   five required spans — ingest, retrieve, rerank, generate,
   guardrail. Reviewed build: 5 of 5.
6. **Approval gate (2.14).** The corpus purge executes only on the
   one valid approval probe (matching action AND tenant); the other
   three probes are refused. Reviewed build: refuse, refuse, refuse,
   execute.

Verdict on the reviewed build: **PRODUCTION-READY** — all six areas
PASS, computed by `exercise/review_harness.py` against
`solution/service.py`, nothing typed in.

The service as first submitted (`exercise/candidate.py`) fails all
six areas — rank-then-filter retrieval leaks 8 cross-tenant results
and drops golden accuracy to 4 of 6, its eval suite misses the
planted regression, its release gate waves a below-bar report
through, its traces omit the guardrail span, and its purge executes
on any non-empty approval object. The capstone video works through
each failure, its cause in the lesson that owns it, and the fix.

## Layout

- `starter/service.py` — the skeleton: corpus, golden set and probes
  given; the five engineering decisions left to you.
- `solution/service.py` — the reviewed build (filter-then-rank
  retrieval, eval with regression probe, eval-gated release, full
  tracing, checked approval records).
- `solution/run_review.py` — prints the shipped numbers from the
  solution's own modules.
- `exercise/review_harness.py` — the rubric as code; exit 0 only
  when every area passes. Run it against your starter build with
  `--candidate`.
- `exercise/candidate.py` — the as-submitted service, kept as the
  review's worked failure case.

## Exercise

Take the starter to PRODUCTION-READY: all six areas green in one
harness run. Then break one area on purpose — swap the filter order,
drop a span, loosen the gate — and confirm the harness names that
area and no other. A review you cannot make fail is not a review.
