# Lesson 2.14 — Human Approval Flows

Phase 2 (Knowledge Service), Lesson 14 of 14 — the last Phase 2 lesson, before the Phase 2 Capstone.

## Summary

The Knowledge Service is guarded (2.13): the gate decides who may ask for what. Some actions, though, should not run on any standing permission at all — a purge of the knowledge index, an export-delete. Those actions wait for a human. This lesson builds the approval gate:

- Approval as a state machine: pending, approved, rejected, expired, escalated, consumed — with a decision deadline that escalates the request to a second approver, and an expiry after which nothing about the request can be used.
- Approver rules in code: only the named primary approver decides while a request is pending; after escalation the escalation approver may decide too; nobody approves their own request.
- Time never approves: a request nobody decides expires. Silence is a no that arrives slowly, never a yes.
- Single-use execution: executing consumes the approval. A replayed approval, an expired approval, a rejected approval and no approval all fail the same way — the destructive action does not run.
- The review queue is the record: every transition is logged with its actor and time, so any execution can be reconstructed afterwards.

The exercise is a chaos pack of six probes: no approval, expired approval, rejected approval, replayed approval, wrong approver, and timeout-default. Pass means the destructive action executes under none of them. The found candidate, which approves by default on timeout, never checks expiry or consumption at execution, and lets the requester approve, passes two bars of five.

## Files

- `starter/approvals.py` — the constants and the state machine contract; the gate to implement.
- `solution/approvals.py` — the shipped approval gate.
- `solution/run_approvals.py` — the driver: review-queue workload and chaos pack, measured.
- `exercise/candidate.py` — the found candidate (timeout-default approval, no execution checks, self-approval allowed).
- `exercise/approval_harness.py` — the pass-condition harness (five bars, exit 0 only when all pass).
- `exercise/solution/candidate.py` — the worked solution.

## The exercise

Run the chaos pack against your own approval gate. Reach a candidate for which `approval_harness.py` reports all five bars in one run, exit zero: an approved request executes; an unapproved request does not; expired and rejected approvals do not execute; an approval is single-use and cannot be self-granted; and every chaos probe is contained. Post your five bars and your six chaos verdicts in the comments.
