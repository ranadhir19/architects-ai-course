"""The Knowledge Service corpus — Phase 2's document set.

Twelve short, original documents. Every later Phase 2 lesson
ingests, chunks, indexes and serves THIS corpus, so its quirks
are deliberate: shared vocabulary across different topics
(refund / payment / approval), one near-duplicate pair with
opposite outcomes (ks-03 vs ks-04, the escalation pair), and
one document whose key word is a negation (ks-07).
"""

DOCS = [
    ("ks-01", "Refund policy basics",
     "A customer can request a refund within thirty days of "
     "payment. Refunds return to the original payment method. "
     "The refund window closes after thirty days and no refund "
     "is issued after the window closes."),
    ("ks-02", "Refund approval steps",
     "A refund above two hundred dollars needs a manager "
     "approval before payment is released. The support agent "
     "records the refund reason, the payment amount and the "
     "approval in the ticket before the refund is processed."),
    ("ks-03", "Escalation when a refund is refused",
     "When a refund is refused the customer can escalate to a "
     "supervisor. The supervisor reviews the payment record and "
     "the refund reason and can reverse the refusal within five "
     "working days."),
    ("ks-04", "Escalation when a payment fails",
     "When a payment fails the customer retries the payment or "
     "uses a second payment method. A failed payment is never "
     "escalated to a supervisor because no charge was taken and "
     "no refund exists to review."),
    ("ks-05", "New engineer onboarding",
     "A new engineer receives a laptop, a repository account "
     "and a mentor on the first day. The onboarding checklist "
     "covers security training, the build pipeline and the "
     "on-call rota in the first two weeks."),
    ("ks-06", "On-call incident response",
     "The on-call engineer acknowledges an incident within "
     "fifteen minutes. The incident record lists the service, "
     "the severity and the first action taken. A severe "
     "incident pages a second engineer and the incident lead."),
    ("ks-07", "Password reset is not an incident",
     "A password reset is a routine support request, not an "
     "incident. Password resets do not page the on-call "
     "engineer and do not open an incident record. Repeated "
     "failed resets are a security signal, not an outage."),
    ("ks-08", "Deploy freeze calendar",
     "No deploy ships during a freeze window. The freeze "
     "calendar lists the release freeze before each holiday "
     "period. An emergency deploy during a freeze needs the "
     "release lead approval and a written reason."),
    ("ks-09", "Backup and restore drill",
     "The backup drill restores a snapshot of the document "
     "store every quarter. The drill record lists the snapshot "
     "time, the restore duration and the documents verified "
     "after the restore completes."),
    ("ks-10", "Access review for contractors",
     "Contractor access expires after ninety days unless a "
     "manager renews it. The access review lists every "
     "contractor account, its owner and its expiry date. "
     "Expired access is removed, never extended silently."),
    ("ks-11", "Customer data retention",
     "Customer support records are retained for two years and "
     "then deleted. Payment records are retained for seven "
     "years for audit. A deletion request removes support "
     "records early but cannot remove payment audit records."),
    ("ks-12", "Mentor programme for engineers",
     "Every new engineer is paired with a mentor for the first "
     "ninety days. The mentor reviews the first deploy, the "
     "first incident response and the first design document "
     "with the engineer."),
]

QUERIES = [
    ("q1", "how many days to request a refund after payment",
     "ks-01"),
    ("q2", "who approves a large refund before it is paid",
     "ks-02"),
    ("q3", "what happens when a payment fails",
     "ks-04"),
    ("q4", "does a forgotten password wake up the on-call engineer",
     "ks-07"),
    ("q5", "when are contractor accounts removed",
     "ks-10"),
]
