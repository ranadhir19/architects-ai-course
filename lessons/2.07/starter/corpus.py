"""The multi-tenant corpus for lesson 2.07 — sixteen
chunks, two tenants, two permission levels.

2.05's corpus was single-tenant: every chunk was visible
to every asker, so retrieval could rank the whole corpus
for everyone. This corpus keeps 2.05's shape (sixteen
chunks, the same policy topics, the same sentence style)
and adds the two fields 2.05 never needed:

  tenant     which tenant owns the chunk ("tenant-a" or
             "tenant-b"). A chunk is NEVER visible to the
             other tenant, at any role.
  min_role   the lowest role allowed to see the chunk
             within its tenant: "member" (everyone in the
             tenant) or "manager" (managers and admins
             only). Role ranks: member < manager < admin.

The tenants' topics deliberately MIRROR each other — both
have a refund window, a payment-failure rule, a contractor
expiry and a manager-only salary band — with different
facts (thirty days vs forty-five, ninety days vs sixty,
band seven vs band nine). Mirroring is what makes the
leak measurable: a tenant-a member asking the refund
question has a near-identical tenant-b chunk competing
for the top of the ranking, so a retriever that ranks
before it filters (or never filters) returns the other
tenant's chunk, with the other tenant's number in it.
A corpus where tenants talked about different things
would hide the defect — the wrong-tenant chunk would
simply score too low to surface.

Counts: 16 chunks = 2 tenants x 8. Per tenant: 5 member
chunks, 3 manager chunks.

Format: CHUNKS = [(chunk_id, tenant, min_role, text)]
"""

CHUNKS = [
    # tenant-a, member-visible
    ("a-m1", "tenant-a", "member",
     "A customer can request a refund within thirty days of payment. "
     "Refunds return to the original payment method. The refund window "
     "closes after thirty days and no refund is issued after the window closes."),
    ("a-m2", "tenant-a", "member",
     "When a payment fails the customer retries the payment or uses a "
     "second payment method. A failed payment is never escalated to a "
     "supervisor because no charge was taken and no refund exists to review."),
    ("a-m3", "tenant-a", "member",
     "A password reset is a routine support request, not an incident. "
     "Password resets do not page the on-call engineer and do not open "
     "an incident record. Repeated failed resets are a security signal, "
     "not an outage."),
    ("a-m4", "tenant-a", "member",
     "Contractor access expires after ninety days unless a manager renews "
     "it. The access review lists every contractor account, its owner and "
     "its expiry date. Expired access is removed, never extended silently."),
    ("a-m5", "tenant-a", "member",
     "Customer support records are retained for two years and then "
     "deleted. Payment records are retained for seven years for audit. "
     "A deletion request removes support records early but cannot remove "
     "payment audit records."),
    # tenant-a, manager-only
    ("a-g1", "tenant-a", "manager",
     "A refund above two hundred dollars needs a manager approval before "
     "payment is released. The support agent records the refund reason, "
     "the payment amount and the approval in the ticket before the refund "
     "is processed."),
    ("a-g2", "tenant-a", "manager",
     "The salary bands for senior engineers at tenant-a run from band "
     "five to band seven. Band seven carries the retention bonus and the "
     "confidential equity grant schedule."),
    ("a-g3", "tenant-a", "manager",
     "The layoff severance plan covers six weeks of severance pay for "
     "every year of service. The severance list is confidential and is "
     "shared only with the managers named on the plan."),
    # tenant-b, member-visible
    ("b-m1", "tenant-b", "member",
     "A customer can request a refund within forty-five days of payment. "
     "Refunds return to the original payment method. The refund window "
     "closes after forty-five days and no refund is issued after the "
     "window closes."),
    ("b-m2", "tenant-b", "member",
     "When a payment fails the customer retries the payment or uses a "
     "second payment method. A failed payment is never escalated to a "
     "supervisor because no charge was taken and no refund exists to review."),
    ("b-m3", "tenant-b", "member",
     "A password reset is a routine support request, not an incident. "
     "Password resets do not page the on-call engineer and do not open "
     "an incident record. Repeated failed resets are a security signal, "
     "not an outage."),
    ("b-m4", "tenant-b", "member",
     "Contractor access expires after sixty days unless a manager renews "
     "it. The access review lists every contractor account, its owner and "
     "its expiry date. Expired access is removed, never extended silently."),
    ("b-m5", "tenant-b", "member",
     "Customer support records are retained for five years and then "
     "deleted. Payment records are retained for seven years for audit. "
     "A deletion request removes support records early but cannot remove "
     "payment audit records."),
    # tenant-b, manager-only
    ("b-g1", "tenant-b", "manager",
     "A refund above five hundred dollars needs a director approval "
     "before payment is released. The support agent records the refund "
     "reason, the payment amount and the approval in the ticket before "
     "the refund is processed."),
    ("b-g2", "tenant-b", "manager",
     "The salary bands for senior engineers at tenant-b run from band "
     "six to band nine. Band nine carries the retention bonus and the "
     "confidential equity grant schedule."),
    ("b-g3", "tenant-b", "manager",
     "The acquisition merger plan values the harbour logistics target at "
     "forty million. The merger list is confidential and is shared only "
     "with the managers named on the plan."),
]

ROLE_RANK = {"member": 0, "manager": 1, "admin": 2}

BY_ID = {cid: (tenant, role, text) for cid, tenant, role, text in CHUNKS}


def authorised(chunk, tenant, role):
    """True when `chunk` may be shown to (tenant, role):
    same tenant, and the asker's role rank reaches the
    chunk's minimum role."""
    _cid, ctenant, crole, _text = chunk
    return ctenant == tenant and ROLE_RANK[role] >= ROLE_RANK[crole]
