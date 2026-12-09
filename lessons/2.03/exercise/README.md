# Exercise 2.03 — Fast, Confident, and Unmeasured

`candidate.py` in this folder is what you FOUND: an IVF index
tuned by feel — 48 clusters, a single probe. It is quick.
Run it:

```
python3 index_harness.py
```

It passes the latency bar easily and the probe bar 5/5, and
it misses the recall bar outright: recall@10 0.5375 against
the 0.90 the bar demands. Nearly half of the neighbours brute
force finds are never even scored, because they sit in
clusters the single probe does not visit. On the Service's
sixteen real chunks none of this shows — the candidate agrees
with brute force on every probe. That is the point of the
scale corpus: an index defect that is invisible at today's
scale is still a defect.

## Your task

Choose an IVF configuration (n_clusters, nprobe) behind the
candidate interface until all three bars pass, measured in
one run on your machine:

1. **Recall** — recall@10 at least 0.90 against brute force
   over the 600-chunk scale corpus, on the 24 held-out
   queries.
2. **Latency** — median per-query latency at most 0.50 times
   brute force's median, same run, same machine.
3. **Probes** — on the Knowledge Service's real chunks, your
   index's top-1 winning document matches brute force on at
   least 4 of the 5 probe questions.

Then defend your configuration in writing from the measured
curve in `../solution/run_index.py`: nprobe=1 scores 0.5583,
nprobe=2 scores 0.8083, nprobe=3 scores 0.9417, nprobe=4
scores 1.0000 (all at 24 clusters). A defence that names what
your chosen point gives up — the neighbours between your
recall and 1.0000, or the latency between your ratio and the
fastest point — beats a defence that claims there is no
trade-off.

The worked answer is in `solution/candidate.py`:

```
python3 index_harness.py --candidate solution/candidate.py
```

It meets all three bars (recall@10 0.9417; latency ratio
about a tenth in the reference run and re-measured live by
the harness; probes 5/5).
