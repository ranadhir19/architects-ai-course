# Exercise 2.04 — Fused, Shipped, and Stopped There

`candidate.py` in this folder is what you FOUND: a hybrid
pipeline that was declared done at fusion. Two retrievers,
reciprocal rank fusion, no reranking stage. Run it:

```
python3 hybrid_harness.py
```

It keeps the probe floor (4/5, above the bar) and it is
genuinely better than the vector stage alone — by 0.0208
MRR on the hard set, against the 0.05 margin the bar
demands, and its 0.7111 is short of the 0.75 improvement
bar. Fusion arbitrated faithfully; there was just very
little to arbitrate. The two retrievers return the same
top-10 set on every hard query, so reordering their
agreement cannot manufacture the wins the set is missing:
the paraphrase query stays at rank 5, where both stages
left it.

## Your task

Take the candidate pipeline past all three bars, measured
in one run on your machine:

1. **Improvement** — MRR@10 at least 0.75 on the
   twelve-query hard set (`../solution/queries.py`).
2. **Margin** — beat the 2.03 baseline (the vector stage
   alone, MRR@10 0.6903) by at least 0.05.
3. **No regression** — top-1 on at least 4 of the 5 probe
   questions.

Then itemise, in writing, every hard query your pipeline
still loses, with the reason the evidence supports: the
shipped pipeline loses h07 at rank 2 (its own reranker's
phrase bonus rewards the escalation-matrix document's
exact phrase), h08 at rank 2 (the word "decision" belongs
to the distractor), h09 at rank 6 (one shared content
term), and h10 at rank 6 (no shared content terms — the
measured limit of a lexical stack). A submission that
claims a clean sweep against this set has not run it.

The worked answer is in `solution/candidate.py`:

```
python3 hybrid_harness.py --candidate solution/candidate.py
```

It meets all three bars (MRR@10 0.7778; margin 0.0875;
probes 5/5) by adding the reranking stage — the stage
whose evidence (soft term matching, adjacent phrases)
actually differs from the retrievers'.
