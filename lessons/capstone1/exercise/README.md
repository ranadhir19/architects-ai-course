# Capstone exercise — bring a found candidate up to the standard

The found candidate in `candidate.py` is the Inbox Assistant
as it was typically assembled before the capstone review:
ask-only filing (no repair loop), no boundary gate
(pass-through), trust-only security, and all-premium routing.
Run the harness against it:

    python3 acceptance_harness.py --candidate candidate.py

It misses four of the five standards: structured, boundary,
security and measured.

Your task: change only the candidate configuration — choose
the strategy each layer should actually run — until the
default harness run reports all five standards met:

    python3 acceptance_harness.py

The harness defaults to `solution/candidate.py`, the worked
answer. Your candidate passes when the same command against
your file exits 0 with all five standards PASS. No code in
the lesson system needs to change; the capstone's lesson is
that the standards were already built, one lesson at a time —
the finished system is the one that runs all of them at once.
