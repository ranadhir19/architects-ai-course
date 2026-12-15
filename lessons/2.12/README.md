# Lesson 2.12 — Observability & Cost Operations

Phase 2 (Knowledge Service), Lesson 12 of 14.

## Summary

The Knowledge Service is deployed behind the 2.11 release
pipeline. Deployment answers "what is live". It cannot answer
the two questions production asks next: why did this request
get slow, and who is this cost for? This lesson instruments
the service so both questions are answered from evidence:
distributed tracing over every request, and cost attribution
per tenant per feature.

Every request runs five stages — ingest, embed, search,
rerank, generate — and in the shipped service every stage
emits a span: stage name, duration, cost, and the attributes
diagnosis needs (rerank passes, the generate stage's model
tier, token counts). Spans of one request share a trace id,
so one request's path across every component can be read as
a single trace. Costs are integer microdollars, so the
per-tenant, per-feature attribution must reconcile exactly
with the trace totals — attribution that does not sum to
the bill is a guess with a table drawn around it.

The exercise injects the two defects production actually
ships. The rerank stage silently runs eight passes instead
of one — the slow stage. The generate stage silently calls
the premium model tier at ten times the standard rate — the
cost leak. Neither crashes anything. In the shipped service
both are findable from the traces alone. The found candidate
— the same service with a single whole-request log line
instead of spans — serves every request correctly and can
find neither: with traces like those, a slow stage and a
cost leak are invisible until the bill and the complaints
arrive together.

## Files

- `starter/observability.py` — stage order and cost model given, instrumentation to implement.
- `solution/observability.py` — the shipped instrumented service and trace analysis.
- `solution/run_observability.py` — the driver: normal and incident workloads, measured.
- `exercise/candidate.py` — the found candidate (no stage spans, no cost attribution).
- `exercise/ops_harness.py` — the pass-condition harness (five bars, exit 0 only when all pass).
- `exercise/solution/candidate.py` — the worked solution.

## The exercise

From traces alone, find the injected slow stage and the
injected cost leak — and prove both. Reach a candidate for
which `ops_harness.py` reports all five bars in one run,
exit 0: every request is served; every trace is complete
(five stage spans, in order, each with duration and cost);
the slow stage is identified from the traces; the cost leak
is identified from the traces; and cost per tenant per
feature reconciles exactly with the trace totals.
