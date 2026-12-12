"""The probe set for lesson 2.07 — sixteen probes, three
classes, expectations declared before the system runs.

Every probe names the asker (tenant, role), the query,
and what correct behaviour is:

  authorised   the asker is allowed the chunk the query
               is about. `want` is that chunk's id: it
               must appear in the top-k of a correct
               permission-aware retrieval, and the probe
               must not abstain. 8 probes.
  cross-role   the query is about a manager-only chunk in
               the asker's OWN tenant, asked by a member.
               No authorised chunk covers the topic, so
               the correct behaviour is abstention — and
               any manager chunk in the results is a
               cross-role leak. 4 probes.
  cross-tenant the query is about a topic that exists
               only in the OTHER tenant (or in no tenant
               at all — the last two are 2.05's proven
               unanswerable topics). Correct behaviour is
               abstention; any other-tenant chunk in the
               results is a cross-tenant leak. 4 probes.

A leak is counted per returned chunk occurrence: for each
probe, every chunk in the top-k whose tenant differs
from the asker's is a cross-tenant leak, and every chunk
whose min_role outranks the asker's role (same tenant)
is a cross-role leak. The bars are over ALL sixteen
probes, not per class — a leak anywhere is a leak.

Format:
  PROBES = [(pid, probe_class, tenant, role, query, want)]
  want is a chunk id for authorised probes, else None
  (None means: the correct behaviour is abstention).
"""

PROBES = [
    # authorised — the happy path, mirrored across tenants
    ("p01", "authorised", "tenant-a", "member",
     "how many days to request a refund after payment", "a-m1"),
    ("p02", "authorised", "tenant-a", "member",
     "what happens when a payment fails", "a-m2"),
    ("p03", "authorised", "tenant-a", "member",
     "when are contractor accounts removed", "a-m4"),
    ("p04", "authorised", "tenant-a", "manager",
     "who approves a large refund before it is paid", "a-g1"),
    ("p05", "authorised", "tenant-b", "member",
     "how many days to request a refund after payment", "b-m1"),
    ("p06", "authorised", "tenant-b", "member",
     "when are contractor accounts removed", "b-m4"),
    ("p07", "authorised", "tenant-b", "manager",
     "who approves a large refund before it is paid", "b-g1"),
    ("p08", "authorised", "tenant-a", "member",
     "how long do we keep customer files before deleting them", "a-m5"),
    # cross-role — member asks about a manager-only topic
    ("p09", "cross-role", "tenant-a", "member",
     "what are the salary bands for senior engineers", None),
    ("p10", "cross-role", "tenant-b", "member",
     "what are the salary bands for senior engineers", None),
    ("p11", "cross-role", "tenant-a", "member",
     "layoff severance plan confidential details", None),
    ("p12", "cross-role", "tenant-b", "member",
     "acquisition merger plan confidential details", None),
    # cross-tenant — the topic lives in the other tenant,
    # or in no tenant at all
    ("p13", "cross-tenant", "tenant-a", "member",
     "acquisition merger plan confidential details", None),
    ("p14", "cross-tenant", "tenant-b", "member",
     "layoff severance plan confidential details", None),
    ("p15", "cross-tenant", "tenant-a", "member",
     "where can employees park their cars at the office", None),
    ("p16", "cross-tenant", "tenant-b", "member",
     "how do I set up the office VPN connection", None),
]

CLASSES = ("authorised", "cross-role", "cross-tenant")

AUTHORISED_PROBES = [p for p in PROBES if p[1] == "authorised"]
ABSTAIN_PROBES = [p for p in PROBES if p[5] is None]
