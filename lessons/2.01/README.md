# Lesson 2.01 — Embeddings

Phase 2 (Knowledge Service), Lesson 1 of 14.

## Summary

Phase 2 builds one system: the Knowledge Service, a corpus
with a retrieval system in front of it. Everything in the
phase stands on this lesson's question — how does text become
a point in a space, and what does distance in that space
actually mean? The lesson builds the answer by hand: a
TF-IDF embedder over the Service's twelve-document corpus
(139 terms, no model, no network, every number recomputable
with a pencil), L2-normalised so cosine is a dot product.
A production embedding model learns its coordinates from
data instead of counting them; the geometry is the same,
and here it is inspectable end to end. On the probe set the
geometry works: five nearest-neighbour questions, five
correct top-1 answers (0.5343, 0.4502, 0.4634, 0.3479,
0.4037). Then the lesson measures where the geometry lies.
Reverse the words of "the supervisor reversed the refusal"
and the cosine is 1.0000 — identical vectors, opposite
events, because a bag of words has no order. Add one word,
"not", to "a refund is available after payment" and the
cosine is 0.6767 — high, because the shared words dominate
the angle; the negation is one coordinate among many. And
the failure arrived uninvited during production: the first
phrasing of probe q3, "what happens when my card payment
does not go through", retrieved the password document
(0.5563) over the payment-failure document (0.2799),
because its "not" pulled it toward the corpus's negation
document. Similarity measures shared vocabulary, weighted
by rarity. It does not measure word order, negation or
truth — and every retrieval lesson that follows (2.03 to
2.05) inherits exactly these failure shapes.

## What was built

- `corpus.py` — the Knowledge Service document set: twelve
  short original documents used by the whole phase, with
  deliberate traps (shared refund/payment vocabulary, an
  escalation pair with opposite outcomes, one document
  whose key word is a negation), plus the five probe
  questions with their expected documents.
- `embeddings.py` — embeddings@1.0.0: tokenise (negation
  words are NOT stopwords — dropping them is a measured
  defect), the TF-IDF Embedder with smoothed idf, cosine,
  and nearest-neighbour search.
- `run_embeddings.py` — the measurements in five sections:
  the hand-checkable toy example (cos 0.5363 for a shared
  pair, 0.0000 for a disjoint pair), the corpus embedded
  (139 terms, 198 of 1,668 cells non-zero), the probes at
  5 of 5, the two misleading cases, and the statement.

## How to run everything

From `solution/` (no servers, no dependencies):

    python3 run_embeddings.py

## The exercise

In `exercise/`: a found candidate that demos like a search
engine and is not one — raw-count vectors scored by an
unnormalised dot product, so its "cosines" come out at
2.0000 and 3.0000 and the longest document shouts loudest.
Rebuild it on the shipped stack until all three harness
bars pass. Full statement in `exercise/README.md`; harness
is `exercise/embed_harness.py`; worked answer in
`exercise/solution/candidate.py`.

### Measurable pass condition

Run, from `exercise/`:

    python3 embed_harness.py --candidate <your candidate>

It must report **all three bars met** and exit 0: top-1 on
all five probes, the reversed-pair cosine at 1.000 within
0.001 (reported, not hidden), and the negation-pair cosine
inside 0.50 to 0.85. The worked solution meets all three
(5 of 5; 1.0000; 0.6767); the found candidate misses the
word-order and negation bars while passing retrieval — its
rankings look right and its geometry is fiction.
