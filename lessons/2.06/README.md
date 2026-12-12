# Lesson 2.06 — Evaluation & Failure Analysis

Phase 2 (Knowledge Service), Lesson 6 of 14.

## Summary

2.05 assembled the Knowledge Service and reported three
counts by hand: grounded 8/8, citations valid, abstention
3/3. This lesson builds the instrument that produces
those counts — and the ones the hand report never
computed — so the service can be measured the same way
after every change, not admired once.

The instrument has four parts. Retrieval metrics (hit
rate at 1 and 3, MRR at 10, recall at 5) judge the ranked
list alone, over the questions that expect an answer.
Answer metrics judge what generation did with the list:
groundedness and citation validity (checked through
2.05's own verifier contract, per citation occurrence),
and abstention accuracy — the behaviour a top-1 score
cannot see. A deterministic local judge — key-term
coverage plus citation verification, no model, no API —
grades answers the way a cheap automated grader does,
and the harness grades the judge in turn: on the shipped
system it agrees with the gold verdicts on 17 of 20
items, and its three false passes are the lesson in
miniature. It verifies that an answer is grounded in
*some* chunk; it cannot tell that the chunk is the wrong
one. Every grounded-but-wrong-topic answer passes it.

The test set is built to the five scenario classes —
positive, negative, boundary, ambiguous, adversarial —
twenty items with their expectations declared before
the system runs. The shipped service scores 17/20:
positive 5/5, negative 4/4, boundary 3/4, ambiguous 2/3,
adversarial 3/4. Its three failures are one defect in
three costumes: a question that needs abstention scores
above the 0.40 threshold on the strength of one shared
word (*laptop* in the VPN question, 0.5114), a vague
question ("how long does it take", 0.8000) retrieves a
confident answer to a question nobody asked, and a
negation flip (payment *succeeds*, 0.4855) is answered
with the payment-failure text. Retrieval on the
answer-expected items is perfect — hit@1 1.0000, MRR@10
1.0000 — and it does not matter: the system's failures
were never in the ranking. That is what failure analysis
is for. The overall number is the average of the slices;
the slices are where the defects live.

## What was built

- `evalset.py` — the twenty-item evaluation set: five
  scenario classes, expectations declared in advance,
  acceptable-document sets for the ambiguous items, and
  forbidden terms for the adversarial ones.
- `evaluator.py` — the harness: retrieval metrics,
  answer metrics, the deterministic judge graded against
  gold, per-class slices, and the naive metric kept in
  the report so its blindness stays visible.
- `run_eval.py` — the measured report, per item and in
  aggregate, for the shipped service (`--service found`
  runs the exercise's regressed candidate through the
  same harness).

## The exercise

Catch the planted quality regression the naive metric
misses: a teammate lowered the abstention threshold
from 0.40 to 0.05, the naive metric (answer accuracy
1.0000, hit@1 1.0000, computed over answer-expected
items only) is identical before and after, and the full
harness watches behaviour fall 17/20 → 14/20 and
abstention accuracy 6/9 → 3/9. Show both metrics, fix
the regression, and prove it with the harness. See
`exercise/README.md`.

## Next

2.07 Metadata, Permissions & Multi-Tenancy makes
retrieval respect who is asking — and the harness built
here is how its leak tests will be measured.
