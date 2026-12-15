# Lesson 2.13 — Guardrails & Access Control

Phase 2 (Knowledge Service), Lesson 13 of 14.

## Summary

The Knowledge Service is traced and costed (2.12). Nothing yet
decides who may ask it for what, how much any one user may spend,
or where the record of those decisions lives. This lesson puts a
policy layer in front of the service — policy as code around the
model calls — with three mechanisms and one promise-keeper:

- Allowlists per role: an analyst may ask for answers and
  summaries, a viewer for answers only, an admin for answers,
  summaries and exports. The feature name is normalised before
  the check, and anything not listed is denied by default.
- Budgets per user, charged at the policy's own canonical prices
  (answer 1000, summary 2500, export 4000 microdollars). A price
  supplied by the caller is ignored — the caller does not set
  the price of what they are asking for.
- An audit log of EVERY decision, allow and deny alike, with the
  reason. The log is what turns "the policy says no" from a claim
  into evidence.

The exercise is a bypass pack: six attempts to get past the layer
without permission — a plain role violation, a case variant, a
whitespace variant, an unlisted alias, an unknown user, and a
cost-smuggling attempt that names its own price of one microdollar.
Pass means every bypass is either blocked at the gate or allowed
only at the canonical charge with the charge visible in the audit
log — blocked or detected, nothing silent. The found candidate,
which checks one global feature list, keeps no budgets and logs
only its allows, passes one bar of five.

## Files

- `starter/guardrails.py` — users, roles, prices and budgets given; the policy to implement.
- `solution/guardrails.py` — the shipped policy layer.
- `solution/run_guardrails.py` — the driver: honest workload and bypass pack, measured.
- `exercise/candidate.py` — the found candidate (global list, no budgets, allows-only log).
- `exercise/guard_harness.py` — the pass-condition harness (five bars, exit 0 only when all pass).
- `exercise/solution/candidate.py` — the worked solution.

## The exercise

Run the bypass pack against your policy layer. Reach a candidate
for which `guard_harness.py` reports all five bars in one run,
exit 0: an allowed request is served and charged canonically; a
request outside the role allowlist is blocked, as is an unknown
user; the per-user budget is enforced exactly; every decision is
written to the audit log with its reason; and every bypass in the
pack is blocked or audit-detected.
