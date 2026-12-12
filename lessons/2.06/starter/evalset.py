"""The evaluation set for lesson 2.06 — STARTER.

Build the set the harness measures the 2.05 service
against. The contract (from the lesson):

  ITEMS — at least 20 items as (iid, question, scenario
  class, expect, docs, terms, forbids):
    expect   "answer" (docs names the acceptable expected
             documents, terms the key terms a grounded
             answer must contain, forbids terms that must
             not appear) or "abstain" (any answer fails).
    classes  the five scenario classes must all appear:
             positive, negative, boundary, ambiguous,
             adversarial — each aimed at a stated defect.
  Every expectation is declared BEFORE the system runs,
  and verified against the corpus by hand: an "abstain"
  item the corpus actually answers is a broken test, not
  a broken system. Reuse 2.05's questions.py as the
  starting point — its 8 answerable and 3 unanswerable
  questions are proven — and extend it into the classes
  it does not cover (boundary items at the edges of the
  measured 0.2308–0.5372 score gap; adversarial items
  whose questions try to move the answer).

The bars the set must support (exercise/eval_harness.py):
hit@1 at least 0.90 over the answer-expected items;
abstention at least 5/9; negative slice at least 3/4;
behaviour at least 16/20.
"""

# TODO 1: the item set — five classes, expectations first.
ITEMS = []

CLASSES = ("positive", "negative", "boundary", "ambiguous", "adversarial")

ANSWER_ITEMS = [it for it in ITEMS if it[3] == "answer"]
ABSTAIN_ITEMS = [it for it in ITEMS if it[3] == "abstain"]
