# Lesson 2.11 — Deployment, CI & Release Gates

Phase 2 (Knowledge Service), Lesson 11 of 14.

## Summary

The Knowledge Service works, is measured, is served, and
survives kills and restarts. None of that matters if a
regressed change can be deployed over it in one commit.
This lesson ships the service properly: containers,
configuration, secrets, and the 2.06 eval harness running
in CI as a merge and release gate — a release condition,
not a report someone reads afterwards.

The shipped pipeline runs four stages in order: test
(unit checks plus a secret scan that blocks a plaintext
key), the eval gate (the 2.06 behaviour bars; the gate
bar is behaviour 17 of 20), build (a container spec that
runs as a non-root user with a healthcheck), and deploy.
A failed stage stops the pipeline — nothing downstream
of a failed gate runs, and a blocked change never
replaces the deployed version.

The exercise is the two pipeline runs the planning path
asks for. The good change (threshold 0.40, behaviour
17/20) deploys. The planted regression (threshold 0.05,
behaviour 14/20 — the same regression 2.06 planted) is
blocked at the eval gate and never deploys. The found
candidate — a pipeline with no eval gate and no secret
scan — deploys both, and the regression with them.

## Files

- `starter/pipeline.py` — stage order given, gates to implement.
- `solution/pipeline.py` — the shipped gated pipeline.
- `solution/run_pipeline.py` — the driver: both pipelines through the release scenarios, measured.
- `exercise/candidate.py` — the found candidate (no gates).
- `exercise/release_harness.py` — the pass-condition harness (five bars, exit 0 only when all pass).
- `exercise/solution/candidate.py` — the worked solution.

## The exercise

Ship a change the eval gate correctly blocks, and one it
correctly passes — and prove both. Reach a candidate for
which `release_harness.py` reports all five bars in one
run, exit 0: the good change deploys; the regressed
change is blocked at the eval gate; the blocked change
does not replace the deployed version; a change carrying
a plaintext secret is blocked at test; and the container
spec is non-root with a healthcheck.
