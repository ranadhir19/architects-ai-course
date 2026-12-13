# Lesson T13 — Self-Healing Loops: When Your Orchestrator Lies to You

Phase 2 (Knowledge Service), extension topic T13 — placed
after 2.10, before 2.11. Added 2026-12-13 by owner
directive as a case-study lesson: a real distributed
pipeline failure, solved end to end.

## Summary

2.10 gave the Knowledge Service an orchestrator with
durable state: a run now survives its worker. But the
orchestrator's picture of the world is still its own
ledger — a record of what it *intended* to happen. This
lesson is about the gap between the ledger and the pool.
A dispatcher sends jobs to a worker pool; two of them die
about two seconds after dispatch, because their bootstrap
looks for an input file in a form the pool never delivers.
Nothing polls the pool's real status, so the ledger says
RUNNING for hours. The dashboard is calm, the queue looks
busy, and the pool produces nothing. The failure is not an
error; it is an absence.

The build closes the gap in five moves, each derived
before it is coded. A **watchdog** polls the pool's real
status on a cycle and corrects the ledger from what it
observes — a job is never reported RUNNING or COMPLETED
on ledger state alone, and staleness is judged per job
class. A **taxonomy** names the failure classes in
advance, each with its signature and the evidence a
diagnosis must carry. **Bounded healing** assigns each
class a tier: one proven repair with a lifetime attempt
cap at tier 1; record-and-flag only at tier 0, where the
hard stops live — no healer spends money, touches
credentials, or publishes. **Verification is by
re-observation**: a repair counts only when a later
observation shows the job healthy, under the class's own
verify rule — and never on the repair's say-so. And the
**gates travel with the job**: the checks and thresholds
are bundled at dispatch and hashed, the worker returns
evidence stamped with the hash of the bundle it actually
received, and the collector rejects evidence whose hash
is not the hash that was sent.

Above the loop sits the pattern that makes it a system
rather than a script: one master self-healing framework
holds the policy, the taxonomy and the incident history,
and every loop gets its own local healer generated from
its declaration — its classes, its repairs, its bounds.
Escalation is the designed exit, not the failure mode:
novel failures, hard-stop classes and repeat offenders go
up, and each resolved escalation is a candidate new class
for the next healer. The metrics that matter are the
escalation rate and how many escalations become local
repairs.

The exercise is the heal pack. The found candidate — a
dispatcher that monitors its own ledger, predicts
completion, and accepts gate evidence unchecked — passes
the happy path and fails everything else: the dead job is
RUNNING (then COMPLETED, by prediction) in its ledger
forever, the slow job is COMPLETED while still running,
the wedged job is never redispatched, and the tampered
bundle's evidence is accepted. The shipped control plane
passes all five bars in one harness run.

## Files

- `starter/healer.py` — the pool and the dispatcher's
  ledger, complete; the supervision loop left to you,
  as guided TODO steps.
- `solution/healer.py` — the shipped control plane
  (pool, watchdog, taxonomy, bounded healer, travelling
  gate bundles, durable incident record).
- `solution/run_healer.py` — the driver: both control
  planes through all five heal-pack scenarios, measured.
- `exercise/candidate.py` — the found candidate (a
  dispatcher that monitors its own ledger).
- `exercise/heal_harness.py` — the pass-condition
  harness (five bars, exit 0 only when all pass).
- `exercise/solution/candidate.py` — the worked
  solution (the shipped control plane, re-exported).

## The exercise

Your orchestrator is lying to you; make it stop. Starting
from the found candidate or the starter, reach a candidate
for which `heal_harness.py` reports all five bars in one
run, exit 0: the happy path completes with no incident
and its evidence accepted; a job whose worker dies at
bootstrap is seen dead on the watchdog's first cycle,
redispatched exactly once under the fixed bootstrap, and
its heal verified by re-observation; a slow job is
reported RUNNING — the pool's truth — after its predicted
duration has passed, and COMPLETED only when the pool
completes it; a job that crashes on every attempt is
redispatched up to its class cap of two and then
escalated, while a hard-stop job is flagged at tier 0
with zero repair attempts; and gate evidence from a
bundle altered in transit is rejected STALE-GATE while
the as-sent bundle's evidence is accepted.
