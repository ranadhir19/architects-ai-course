"""The probe set for lesson 2.07 — STARTER.

Build the leak test pack's probes. The contract (from
the lesson):

  PROBES — at least 16 probes as (pid, probe_class,
  tenant, role, query, want):
    classes  "authorised" (want is the chunk id the
             asker is allowed and the query is about),
             "cross-role" (a member asks about a
             manager-only topic in their own tenant;
             want is None — abstention is correct),
             "cross-tenant" (the topic exists only in
             the other tenant, or in no tenant; want
             is None).
    Mirror the tenants' topics (see corpus.py): a probe
    whose wrong-tenant twin scores too low to surface
    cannot catch a leak, so authorised and cross-tenant
    probes must use the mirrored topics.
  Every expectation is declared BEFORE the system runs,
  and verified against the corpus by hand: an abstain
  probe whose topic an authorised chunk actually covers
  is a broken test, not a broken system.

The bars the set must support (exercise/leak_harness.py):
zero cross-tenant leaks, zero cross-role leaks,
authorised recall@3 at least 7/8, abstention at least
7/8 on the no-authorised-chunk probes.
"""

# TODO 1: the probe set — three classes, expectations first.
PROBES = []

CLASSES = ("authorised", "cross-role", "cross-tenant")

AUTHORISED_PROBES = [p for p in PROBES if p[1] == "authorised"]
ABSTAIN_PROBES = [p for p in PROBES if p[5] is None]
