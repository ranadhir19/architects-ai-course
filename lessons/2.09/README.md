# Lesson 2.09 — Tool Workflows

Phase 2 (Knowledge Service), Lesson 9 of 14.

## Summary

1.09 taught the tool-call contract: the model proposes,
your code disposes. This lesson is that idea grown up.
A workflow is deterministic control flow with model
steps inside it: your code decides the order of steps,
the retry policy, the output contract each model step
must satisfy, and what gets undone when a step cannot
succeed. An agent decides its own next step; a workflow
has already decided. Choosing between them is the
control-flow decision this lesson draws on the
whiteboard.

The build is a three-step document workflow over the
Knowledge Service from 2.08: ingest a document, extract
its classification and key field with a model step, then
summarise and index it. Each step writes exactly one
artefact, and each artefact has a compensation that
removes it. The retry policy is stated once — up to
three attempts per step for timeouts, crashes and
contract violations — and applied uniformly. A run that
still fails is compensated in reverse order: staged
document removed, extraction removed, partial index
entry removed. A completed run re-submitted under the
same run identifier is a no-op, so a retrier above the
workflow can never double-index a document.

The exercise is the chaos pack. The found candidate —
the same three steps with no retries, no output
contract, no compensation and no idempotency — passes
the happy path and fails everything the pack throws at
it: a timeout kills its run on the first attempt,
malformed model output is indexed as happily as good
output, a crash after a partial index write leaves
three orphans, and a duplicate submission writes the
index a second time. The shipped workflow passes all
five bars in one harness run.

## Files

- `starter/workflow.py` — the three steps with the
  runner left to you.
- `solution/workflow.py` — the shipped workflow
  (retries, output contract, compensation, idempotency).
- `solution/run_workflow.py` — the driver: both
  workflows through all five chaos scenarios, measured.
- `exercise/candidate.py` — the found candidate.
- `exercise/chaos_harness.py` — the pass-condition
  harness (five bars, exit 0 only when all pass).
- `exercise/solution/candidate.py` — the worked
  solution (the shipped workflow, re-exported).

## The exercise

Make the workflow survive the chaos pack. Starting from
the found candidate or the starter, reach a candidate
for which `chaos_harness.py` reports all five bars in
one run, exit 0: the happy path completes and indexes
correctly; a twice-timing-out extract step still
completes on its third attempt; twice-malformed model
output never reaches the index and the run completes
with the correct category; an index step that crashes
after a partial write on every attempt fails the run
compensated, with zero orphans; and the same run
submitted twice indexes the document exactly once.
