# Exercise 2.01 — Rankings That Look Right, Geometry That Is Fiction

`candidate.py` in this folder is what you FOUND: raw-count
vectors scored by a dot product. Run it:

```
python3 embed_harness.py
```

It passes the retrieval bar — all five probes land on the
right document — and misses the other two. Its reversed-pair
"cosine" is 2.0000 and its negation-pair "cosine" is 3.0000,
which are not cosines at all: nothing was normalised, so the
numbers measure document length as much as direction. On a
twelve-document corpus the rankings survive anyway. That is
exactly why this defect ships in real systems: the demo
works, the geometry is fiction, and the failure only shows
at corpus scale, where the longest document wins every query
it shares a word with.

## Your task

Rebuild the candidate on the lesson's shipped stack
(`../solution/embeddings.py`) until all three bars pass:

1. **Retrieval** — top-1 on all five probe questions.
2. **Word-order** — your cosine for "the supervisor
   reversed the refusal" against its reversal must come out
   at 1.000 within 0.001. The bar is not to fix the failure;
   a bag-of-words embedder cannot. The bar is to REPORT it:
   a retrieval system that cannot state its own blind spot
   will sell it as confidence.
3. **Negation** — your cosine for the negation pair must
   land inside 0.50 to 0.85: high, because the words are
   shared; below 1, because the negation is a real
   coordinate. If your tokeniser drops "not" as a stopword
   you will measure exactly 1.0000 and fail this bar — that
   is the lesson's production incident (probe q3's first
   phrasing retrieved the password document at 0.5563 over
   the payment document at 0.2799) in miniature.

Then write up, in your own words, one further case where
similarity misleads on this corpus, and explain it from the
geometry: which coordinates are shared, which are missing,
and why the angle cannot see the difference.

The worked answer is in `solution/candidate.py`:

```
python3 embed_harness.py --candidate solution/candidate.py
```

It meets all three bars (5 of 5; 1.0000; 0.6767).
