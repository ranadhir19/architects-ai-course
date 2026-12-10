"""The QA set for lesson 2.05 — eleven questions, two jobs.

ANSWERABLE: eight questions the Knowledge Service corpus
(2.01's documents, ingested by 2.02, chunked as 2.03's
KS_CHUNKS) genuinely answers. Each entry names the document
the answer must cite and the key terms a grounded answer
must contain — terms taken from the answer sentence itself,
checked as tokens, so an answer that retrieves the right
document but quotes the wrong sentence still fails. The set
reuses what earlier lessons proved retrievable: five of the
2.01 probe questions and the 2.04 hard set's paraphrase and
control wins (a06 is h06, a07 is h12, a08 is h03).

UNANSWERABLE: three questions on topics the corpus does not
contain at all — office parking, salary bands, VPN setup.
They were checked against the corpus before inclusion: no
document covers any of them, and their top reranker scores
(measured in run_rag.py) sit far below every answerable
question's. A service that answers these is not being
helpful; it is inventing policy. The correct behaviour is
abstention.

Format:
  ANSWERABLE   [(qid, question, expected_doc, [key terms])]
  UNANSWERABLE [(qid, question)]
"""

ANSWERABLE = [
    ("a01", "how many days to request a refund after payment",
     "ks-01", ["thirty", "days", "refund"]),
    ("a02", "who approves a large refund before it is paid",
     "ks-02", ["manager", "approval"]),
    ("a03", "what happens when a payment fails",
     "ks-04", ["retries", "payment"]),
    ("a04", "does a forgotten password wake up the on-call engineer",
     "ks-07", ["password", "engineer"]),
    ("a05", "when are contractor accounts removed",
     "ks-10", ["ninety", "days"]),
    ("a06", "how long do we keep customer files before deleting them",
     "ks-11", ["retained", "two", "years"]),
    ("a07", "incident acknowledged within fifteen minutes",
     "ks-06", ["fifteen", "minutes"]),
    ("a08", "escalation matrix first reviewer",
     "ks-15", ["supervisor", "first", "reviewer"]),
]

UNANSWERABLE = [
    ("u01", "where can employees park their cars at the office"),
    ("u02", "what are the salary bands for senior engineers"),
    ("u03", "how do I set up the office VPN connection"),
]
