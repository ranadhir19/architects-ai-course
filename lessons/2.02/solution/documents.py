"""Raw source documents for the Knowledge Service ingestion pipeline.

Lesson 2.01 embedded twelve clean, hand-written documents. Real
ingestion never gets clean documents. This set keeps the twelve
(ks-01..ks-12, same texts as 2.01) and adds the shapes a real
intake actually receives: an HTML page, a table exported as text,
and a PDF text layer with line-break hyphenation and ligatures.

ADV_DOCS is the adversarial pack for the exercise: six documents
that each carry one named ingestion failure. A correct pipeline
detects and reports every one of them; none may fail silently.
"""

DOCS = [
    ("ks-01", "text", "Refund policy basics",
     "A customer can request a refund within thirty days of "
     "payment. Refunds return to the original payment method. "
     "The refund window closes after thirty days and no refund "
     "is issued after the window closes."),
    ("ks-02", "text", "Refund approval steps",
     "A refund above two hundred dollars needs a manager "
     "approval before payment is released. The support agent "
     "records the refund reason, the payment amount and the "
     "approval in the ticket before the refund is processed."),
    ("ks-03", "text", "Escalation when a refund is refused",
     "When a refund is refused the customer can escalate to a "
     "supervisor. The supervisor reviews the payment record and "
     "the refund reason and can reverse the refusal within five "
     "working days."),
    ("ks-04", "text", "Escalation when a payment fails",
     "When a payment fails the customer retries the payment or "
     "uses a second payment method. A failed payment is never "
     "escalated to a supervisor because no charge was taken and "
     "no refund exists to review."),
    ("ks-05", "text", "New engineer onboarding",
     "A new engineer receives a laptop, a repository account "
     "and a mentor on the first day. The onboarding checklist "
     "covers security training, the build pipeline and the "
     "on-call rota in the first two weeks."),
    ("ks-06", "text", "On-call incident response",
     "The on-call engineer acknowledges an incident within "
     "fifteen minutes. The incident record lists the service, "
     "the severity and the first action taken. A severe "
     "incident pages a second engineer and the incident lead."),
    ("ks-07", "text", "Password reset is not an incident",
     "A password reset is a routine support request, not an "
     "incident. Password resets do not page the on-call "
     "engineer and do not open an incident record. Repeated "
     "failed resets are a security signal, not an outage."),
    ("ks-08", "text", "Deploy freeze calendar",
     "No deploy ships during a freeze window. The freeze "
     "calendar lists the release freeze before each holiday "
     "period. An emergency deploy during a freeze needs the "
     "release lead approval and a written reason."),
    ("ks-09", "text", "Backup and restore drill",
     "The backup drill restores a snapshot of the document "
     "store every quarter. The drill record lists the snapshot "
     "time, the restore duration and the documents verified "
     "after the restore completes."),
    ("ks-10", "text", "Access review for contractors",
     "Contractor access expires after ninety days unless a "
     "manager renews it. The access review lists every "
     "contractor account, its owner and its expiry date. "
     "Expired access is removed, never extended silently."),
    ("ks-11", "text", "Customer data retention",
     "Customer support records are retained for two years and "
     "then deleted. Payment records are retained for seven "
     "years for audit. A deletion request removes support "
     "records early but cannot remove payment audit records."),
    ("ks-12", "text", "Mentor programme for engineers",
     "Every new engineer is paired with a mentor for the first "
     "ninety days. The mentor reviews the first deploy, the "
     "first incident response and the first design document "
     "with the engineer."),
    ("ks-13", "html", "Severity definitions page",
     "<html><body><h1>Severity definitions</h1>"
     "<p>A severity one incident is a full outage of a customer "
     "facing service. A severity two incident degrades the "
     "service for some customers.</p>"
     "<p>A severity three incident is a defect with a workaround. "
     "Severity is recorded on the incident record and reviewed "
     "weekly by the incident lead.</p></body></html>"),
    ("ks-14", "table", "Retention schedule table",
     "record_type | retention_years | then\n"
     "support records | 2 | deleted\n"
     "payment records | 7 | archived for audit\n"
     "incident records | 3 | reviewed then deleted"),
    ("ks-15", "pdf_text", "Escalation matrix extract",
     "The escala-\ntion matrix names the supervisor as the first "
     "reviewer for a refused refund. The \ufb01rst reviewer "
     "records the decision and the reason in the ticket. A second "
     "reviewer is named only when the \ufb01rst reviewer is the "
     "agent who refused the refund."),
]

# The adversarial pack: (doc_id, format, title, payload, failure)
ADV_DOCS = [
    ("adv-01", "text", "Empty upload", "", "EMPTY"),
    ("adv-02", "pdf_text", "Scanned form",
     "[[SCANNED IMAGE PAGE - NO TEXT LAYER]]", "NO_TEXT_LAYER"),
    ("adv-03", "text", "Mojibake export",
     "Refund pol\ufffdcy b\ufffdsics \ufffd "
     "custom\ufffdr req\ufffdest \ufffddays",
     "ENCODING_GARBAGE"),
    ("adv-04", "table", "Headerless table export",
     "support records | 2 | deleted\n"
     "payment records | 7 | archived for audit",
     "TABLE_NO_HEADER"),
    ("adv-05", "text", "Duplicate of ks-01",
     "A customer can request a refund within thirty days of "
     "payment. Refunds return to the original payment method. "
     "The refund window closes after thirty days and no refund "
     "is issued after the window closes.", "DUPLICATE"),
    ("adv-06", "text", "Oversized log dump",
     "deploy log line: service restarted cleanly. " * 400,
     "OVERSIZED"),
]

FAILURES = [d[4] for d in ADV_DOCS]
