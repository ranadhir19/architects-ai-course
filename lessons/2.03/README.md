# Lesson 2.03 — Vector Search & Indexing

Phase 2 (Knowledge Service), Lesson 3 of 14.

## Summary

Lesson 2.02 handed this lesson sixteen provenance-carrying
chunks. Sixteen chunks need no index — brute force scores all
of them in a blink, exactly. But an index is a promise about
the corpus the service will become, so this lesson measures
indexing where it actually bites. Two indexes are built over
the same vectors, under one contract. Brute force scores every
vector for every query: exact by construction, and therefore
the ground truth everything else is measured against. The
IVF index partitions the vectors into clusters at build time
(deterministic k-means — evenly spaced seeds, fixed
iterations, no randomness, so two builds agree) and at query
time scores only the nearest few clusters: vectors in
unprobed clusters are never scored, which is exactly where
the speed comes from and exactly where the recall goes.

The trade-off is measured, not asserted. Over a deterministic
600-chunk scale corpus generated from the Service's own topic
vocabulary (the generator ships in the pack — an instrument,
not a claim about real documents), recall@10 against brute
force runs 0.5583 at nprobe=1, 0.8083 at nprobe=2, 0.9417 at
nprobe=3, and 1.0000 at nprobe=4. The shipped configuration
(24 clusters, nprobe=3) holds recall@10 at 0.9417 while its
median query latency is about a tenth of brute force's in the
reference run (9.789 ms against 1.071 ms — latency is
machine-relative and the exercise harness re-measures it on
your machine; the recall curve is the portable number). On
the Service's real sixteen chunks both indexes answer the
five probe questions identically, top-1 document 5/5: the
approximation is invisible at today's scale and priced at
tomorrow's.

## What was built

- `chunks.py` — the two corpora: KS_CHUNKS (2.02's sentence
  output over the fifteen source documents, 16 chunks) and
  SCALE_CHUNKS (600 deterministic generated chunks) plus 24
  held-out QUERIES whose ground truth is computed by brute
  force at run time, never stored.
- `vector_index.py` — BruteForceIndex, IVFIndex
  (n_clusters / nprobe / iters), and recall_at_k.
- `run_index.py` — the measured report: probe correctness on
  the real chunks, the recall curve, and median latencies.
  All recall numbers re-derived by `validate.py` check 17.

## The exercise

Tune an IVF configuration until it meets all three bars —
recall@10 at least 0.90, median latency at most half of
brute force's, and probe agreement with brute force on the
real chunks — then defend your point on the measured curve.
See `exercise/README.md`.

## Next

2.04 Hybrid Search & Reranking asks when keywords beat
vectors, and combines both over this lesson's index.
