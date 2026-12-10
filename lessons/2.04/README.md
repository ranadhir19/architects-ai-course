# Lesson 2.04 — Hybrid Search & Reranking

Phase 2 (Knowledge Service), Lesson 4 of 14.

## Summary

Lesson 2.03 left the Service with one retriever: a vector
index, exact on today's sixteen chunks, measured at scale.
This lesson asks when keywords beat vectors, builds the
keyword stage (BM25), fuses the two stages' rankings, and
adds a reranker — and measures every stage against the last
on a twelve-query hard set built to separate them, because
the five probe questions cannot: every stage answers those
5/5.

The measured story is not the brochure story. The two
retrievers' top-10 sets are identical on every hard query —
both are lexical scorers over the same tokens, so they agree
about *which* chunks are relevant and disagree only about
order. Reciprocal rank fusion therefore has little to
arbitrate: MRR@10 moves from 0.6903 (vector) and 0.7111
(BM25) to 0.7111 fused. Where the stages do separate, they
separate by query family. On the keyword query (h05) BM25's
saturation beats cosine's dilution outright — the vector
stage ranks the retention table fourth, BM25 first. On the
paraphrase query (h06) both retrievers strand the answer at
rank 5, and the stage that rescues it is the reranker: its
soft matching counts *deleting* as covering *deleted* and
*deletion*, and the answer rises to rank 1. The full hybrid
scores MRR@10 0.7778, top-1 8/12 against 7/12 for every
earlier stage — and the report itemises its losses with the
same care as its wins: the reranker's own phrase bonus hands
h07 to the escalation-matrix document (its text contains the
exact phrase "refused refund"), the distractor h08 stays
second at every stage, and h09/h10 stay at rank 6 — one
shares a single content term with its answer, the other
shares none, and no lexical stage can fix either. That last
pair is the measured case for the learned embeddings this
stack does not have.

## What was built

- `queries.py` — the hard set: twelve queries in seven
  named families (exact, keyword, paraphrase, fusion,
  distractor, loss, control), each with the document it
  must surface.
- `hybrid.py` — BM25Index, reciprocal_rank_fusion, the
  Reranker (idf-weighted coverage, trigram-Dice soft
  matching, adjacent-bigram bonus), and HybridSearch.
- `run_hybrid.py` — the measured report: the per-query
  stage table, MRR@10 per stage, retriever agreement, probe
  floor, and the itemised wins and losses. All numbers
  re-derived by `validate.py` check 18.

## The exercise

Beat the 2.03 baseline on the hard set: MRR@10 at least
0.75, a margin of at least 0.05 over the vector stage
alone, and no probe regressions — with the losses your
pipeline still makes itemised, not hidden. See
`exercise/README.md`.

## Next

2.05 RAG, End to End assembles 2.01–2.04 into the whole
Knowledge Service: ingestion to answer, with citations.
