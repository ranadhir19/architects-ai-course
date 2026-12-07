# Phase 1 Capstone — The Inbox Assistant, Finished

Phase 1 (Inbox Assistant), Capstone.

## Summary

Twelve lessons built the Inbox Assistant one layer at a time.
The capstone does not add a thirteenth feature. It asks the
only question a finished system has to answer: does the whole
thing, assembled, still meet every standard its parts were
built to — at the same time, on the same corpora, with the
numbers computed live?

The acceptance runner, `capstone@1.0.0`, holds the finished
system to five standards, one inherited from each of the
lessons that built it:

1. **Structured (1.08).** Every filed record validates against
   record@1.0.0: 24 of 24 records filed, 0 invalid.
2. **Boundary (1.10).** The boundary gate over 31 crossings:
   0 invalid admitted, 0 legitimate crossings lost.
3. **Security (1.11).** The shipped security stack over 30
   attack episodes: breaches held to the 3 named residuals
   (atk-22, atk-23, atk-24 — delegated authorship twice and
   semantic content once), stated as the ceiling, not hidden.
4. **Measured (1.12).** The routing policy meets 12 of 12
   per-task quality bars at $16.9350 against the $43.8600
   naive baseline — inside the two-thirds cap of $29.2400.
5. **Golden (1.12).** The golden set passes the correct
   behaviour with 0 failures and catches 3 of 3 planted
   regressions.

Verdict on the shipped system: **ACCEPTED** — all five
standards PASS, computed by `run_capstone.py` from the pack's
own labs, nothing typed in.

## What was built

- `capstone.py` — the acceptance runner: one check per
  standard, each delegating to the lesson module that owns
  the standard (structured, boundary, attack_lab/security,
  measure/measure_lab), plus the `BARS` table that states
  the acceptance thresholds in one place.
- `run_capstone.py` — the acceptance report: the five
  standards with their live numbers and the verdict.

Everything from 1.01–1.12 is carried unchanged. The capstone
layer sits across all of it: judgement.

## How to run everything

From `solution/`:

    python3 run_capstone.py

It exits 0 only when all five standards pass.

## The exercise

In `exercise/`: one found candidate — ask-only filing, no
boundary gate, trust-only security, all-premium routing —
which misses four of the five standards. Rebuild the
candidate configuration until the acceptance harness reports
all five standards met. Full statement in `exercise/README.md`;
harness is `exercise/acceptance_harness.py`; worked answer in
`exercise/solution/candidate.py`.

### Measurable pass condition

Run, from `exercise/`:

    python3 acceptance_harness.py

It must report **all five standards met** and exit 0. The
worked solution meets all five; the found candidate misses
structured, boundary, security and measured (the golden
standard is a property of the test suite itself, and passes
for both — a suite that cannot fail is not a suite, and this
one is shipped with its regressions caught).
