# Lesson 2.10 — Workflow Orchestration & Durable State

Phase 2 (Knowledge Service), Lesson 10 of 14.

## Summary

2.09 built a workflow that survives timeouts, bad outputs
and partial failures — inside one process. But a workflow
that runs for minutes or hours will, sooner or later, be
running when its worker dies: a deploy, a crash, a machine
reclaimed. Everything the run had done — its steps, its
attempt counts, its place in the pipeline — lived in that
process's memory, and dies with it. This lesson is about
the state, not the steps: scheduling, durable state, and
resumability across long-running flows.

The build places the 2.09 three-step document workflow on
an orchestrator. A durable state store checkpoints every
run after every step: status, steps completed, attempt
counts, staged artefacts. A run registry records every
submitted run identifier durably, so a completed run
re-submitted after a restart is a no-op. A scheduler
holds each run until its due tick arrives. And the resume
protocol is the lesson's core: a new worker on the same
store loads the run's record and continues at the first
step with no checkpoint — completed steps are never
re-executed — while the index commit, keyed by run
identifier and counted only when it commits, keeps a
killed-and-resumed run at exactly one index entry and one
counted write.

The exercise is the kill pack. The found candidate — the
same steps driven by a loop that keeps all state in its
own memory, ignores due ticks, and checkpoints nothing —
passes the happy path and fails everything else: kill its
worker and the run is simply gone; restart and re-submit
a completed run and it executes a second time and writes
the index again; give it a future due tick and it runs
the moment work is called, tick or no tick. The shipped
orchestrator passes all five bars in one harness run.

## Files

- `starter/orchestrator.py` — the steps and scheduler
  shape, with durability left to you.
- `solution/orchestrator.py` — the shipped orchestrator
  (durable store, checkpoints, registry, scheduler,
  resume, exactly-once commit).
- `solution/run_orchestrator.py` — the driver: both
  orchestrators through all five resume scenarios,
  measured.
- `exercise/candidate.py` — the found candidate
  (in-memory state, no checkpoints, no scheduler).
- `exercise/resume_harness.py` — the pass-condition
  harness (five bars, exit 0 only when all pass).
- `exercise/solution/candidate.py` — the worked
  solution (the shipped orchestrator, re-exported).

## The exercise

Kill the worker mid-run; the run must resume and complete
exactly once. Starting from the found candidate or the
starter, reach a candidate for which `resume_harness.py`
reports all five bars in one run, exit 0: the happy path
completes and indexes correctly; a worker killed after
the extract checkpoint is resumed by a new worker that
completes the run without re-executing ingest or extract;
a worker killed during the index write leaves a partial
entry that resume completes at exactly one entry and one
counted write; a completed run re-submitted after a
restart is answered DUPLICATE and writes nothing; and a
run due at tick 5 has not started at tick 3 and completes
when tick 5 arrives.
