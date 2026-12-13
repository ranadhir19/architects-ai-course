# Exercise — AIE T13: your orchestrator is lying; make it stop

The found candidate (`candidate.py`) dispatches jobs and
monitors its own ledger. It passes the happy path and
nothing else: it never looks at the pool. Run the harness
against it:

    python3 heal_harness.py

It passes one bar of five. Fix the candidate — or finish
the starter — until, in one run:

    python3 heal_harness.py --candidate YOUR-FILE

reports all five bars and exits 0:

1. happy — a clean job completes, reported status matches
   the pool, no incident is opened, nothing is
   redispatched, gate evidence ACCEPTED;
2. silent-death — a job whose worker dies at bootstrap is
   seen dead by the watchdog's first cycle, diagnosed as
   bootstrap_input_form, redispatched exactly once with
   the locate-tree bootstrap, VERIFIED_HEALED by a later
   observation, and completes;
3. truth-wins — a slow job is reported RUNNING (the
   pool's truth) after its predicted duration passes,
   and COMPLETED only when the pool completes it;
4. bounded-heal — a job that crashes mid-run on every
   attempt is redispatched up to its class cap (2) and
   then ESCALATED as a repeat offender; a hard-stop job
   (credential rotation) is flagged at tier 0 with zero
   repair attempts;
5. gate-travel — evidence from the bundle as sent is
   ACCEPTED; evidence from a bundle altered in transit
   is rejected STALE-GATE.

The worked solution is `solution/candidate.py`; the
shipped control plane it re-exports is
`../solution/healer.py`, and `../solution/run_healer.py`
drives both candidates through the same scenarios and
prints the measured summary the lesson quotes.
