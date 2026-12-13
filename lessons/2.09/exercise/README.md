# Exercise — AIE 2.09: survive the chaos pack

The found candidate (`candidate.py`) runs the happy
path and nothing else. Run the harness against it:

    python3 chaos_harness.py

It passes one bar of five. Fix the candidate — or
finish the starter — until, in one run:

    python3 chaos_harness.py --candidate YOUR-FILE

reports all five bars and exits 0:

1. happy — a clean run completes and indexes the
   document with category policy;
2. timeout — the extract step times out twice and the
   run still completes, on the third attempt;
3. bad-output — the extract step returns malformed
   output twice; the garbage never reaches the index
   and the run completes with the correct category;
4. partial — the index step crashes after a partial
   write on every attempt; the run fails compensated
   with zero orphan artefacts;
5. idempotent — the same run submitted twice indexes
   the document exactly once.

The worked solution is `solution/candidate.py`; the
shipped workflow it re-exports is
`../solution/workflow.py`.
