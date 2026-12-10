"""The QA set for lesson 2.05 — STARTER.

Build the evaluation set the service is measured against.
The contract (from the lesson):

  ANSWERABLE — at least 8 questions the corpus genuinely
  answers, as (qid, question, expected_doc, [key terms]).
  The expected document is the document the answer must
  cite; the key terms are terms from the answer sentence
  itself that a grounded answer must contain, checked as
  tokens. Reuse what earlier lessons proved retrievable:
  the 2.01 probe questions and the 2.04 hard set's wins
  are the known-good starting points — verify each one
  against your own service before keeping it.

  UNANSWERABLE — at least 3 questions, as (qid, question),
  on topics the corpus does not contain at all (nothing in
  the fifteen documents covers them). Verify the absence
  twice: read the corpus, and check that each question's
  top reranker score sits far below every answerable
  question's — a question that retrieves strongly is not
  unanswerable, whatever its topic sounds like.

The bars the set must support (exercise/rag_harness.py):
at least 7/8 answerable answered with the expected document
cited and the key terms present; 100% of citations verify;
at least 2/3 unanswerable correctly abstained.
"""

# TODO 1: the answerable set — (qid, question, doc, terms).
ANSWERABLE = []

# TODO 2: the unanswerable set — (qid, question).
UNANSWERABLE = []
