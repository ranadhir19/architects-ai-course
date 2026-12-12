# Lesson 2.07 — Metadata, Permissions & Multi-Tenancy

Phase 2 (Knowledge Service), Lesson 7 of 14.

## Summary

Every lesson so far retrieved from one corpus for one
implicit reader. Real knowledge services have many
readers who must not see each other's material — and a
retriever that ranks the whole corpus and filters the
results afterwards leaks, measurably. This lesson makes
retrieval respect who is asking, and measures the leak
it prevents.

The corpus becomes multi-tenant: sixteen chunks, two
tenants with mirrored topics and different facts (a
refund window of thirty days in one tenant, forty-five
in the other; contractor access expiring after ninety
days vs sixty; manager-only salary bands, band seven vs
band nine), each chunk carrying a tenant and a minimum
role. Mirroring is the test design, not decoration: the
wrong tenant's chunk is the strongest competitor for the
top of the ranking, so a permission defect cannot hide
behind weak scores.

The shipped service is filter-then-rank. For an asker
(tenant, role) the corpus is first reduced to the
authorised subset — same tenant, role rank reaching the
chunk's minimum role — and 2.04's hybrid retriever,
unchanged, ranks that subset alone. A chunk outside the
subset is never a candidate, so it cannot leak however
well it would have scored. Abstention is 2.05's,
unchanged (threshold 0.40), and it composes with
permissions: a member asking about a manager-only topic
has no authorised chunk on it, the filtered ranking tops
out below the threshold, and the service abstains —
without confirming the restricted material exists,
which would itself be a leak.

The measured result, over sixteen probes (eight
authorised, four cross-role, four cross-tenant): the
shipped service returns zero cross-tenant leaks and
zero cross-role leaks, authorised recall at top-3 is
8/8, and abstention on the eight probes with no
authorised chunk is 8/8. The found rank-then-filter
state, over the same probes with the same retrieval
core, returns 23 cross-tenant and 13 cross-role leaked
chunks in its top-3 results — while its authorised
recall is also 8/8. Retrieval quality and permission
correctness are independent axes; a system can be
excellent at one and wide open at the other, and only
a leak test measures the second.

## What was built

- `corpus.py` — the multi-tenant corpus: sixteen
  chunks, two tenants, member/manager permission
  levels, mirrored topics with tenant-specific facts.
- `probes.py` — the sixteen-probe leak test pack:
  authorised, cross-role and cross-tenant probes with
  expectations declared before the system runs.
- `service.py` — TenantService: filter-then-rank over
  2.04's unchanged HybridSearch, per-asker authorised
  subsets, 2.05's abstention threshold and extractive
  cited answers.
- `run_service.py` — the measured report, per probe and
  in aggregate (`--service found` runs the exercise's
  broken candidate through the same probes).

## The exercise

Take the found rank-then-filter service — it ranks the
whole corpus and lets the ranked list reach the answer
stage unfiltered, leaking 36 chunks across the probe
set — past four bars: zero cross-tenant leaks, zero
cross-role leaks, authorised recall at top-3 at least
7/8, abstention at least 7/8. The fix is moving the
filter, not tightening it. See `exercise/README.md`.

## Next

2.08 Serving with FastAPI puts this service behind an
API: the permission-aware Knowledge Service, served —
with the asker's identity arriving on the request,
where it belongs.
