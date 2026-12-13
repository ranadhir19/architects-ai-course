# Exercise — AIE 2.10: kill the worker; resume exactly once

The found candidate (`candidate.py`) runs the happy path
and nothing else: all of its state lives in its own
memory. Run the harness against it:

    python3 resume_harness.py

It passes one bar of five. Fix the candidate — or finish
the starter — until, in one run:

    python3 resume_harness.py --candidate YOUR-FILE

reports all five bars and exits 0:

1. happy — a clean orchestrated run completes and
   indexes the document with category policy;
2. kill-resume — the worker is killed after the extract
   checkpoint; a new worker resumes and completes the
   run without re-executing ingest or extract;
3. exactly-once — the worker is killed during the index
   write; resume completes the run with exactly one
   index entry and one counted index write;
4. duplicate — a completed run re-submitted after a
   restart is answered DUPLICATE and writes nothing;
5. schedule — a run due at tick 5 has not started at
   tick 3 and completes when tick 5 arrives.

The worked solution is `solution/candidate.py`; the
shipped orchestrator it re-exports is
`../solution/orchestrator.py`.
