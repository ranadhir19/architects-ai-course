"""The hard query set for lesson 2.04 — twelve queries, each
with a named job.

The Knowledge Service's five probe questions (2.01) are all
easy: every stage in this lesson answers them 5/5. A hard set
exists to separate the stages, so each query here was chosen
because at least one stage measurably fails it or wins it:

  exact       rare or field-style terms (a table's column
              name, a matrix, a rota) — the keyword home turf
  keyword     a query where BM25's saturation beats the
              vector stage's cosine dilution outright
  paraphrase  the asker's words differ from the document's
              (deleting vs deleted vs deletion) — no exact
              stage ranks the answer first; the reranker's
              soft matching is what lifts it
  fusion      the stages disagree and fusion arbitrates —
              including the query where the reranker's phrase
              bonus then hands the win back (h07)
  distractor  a near-duplicate document shares the query's
              vocabulary and the discriminating word appears
              in neither document — a named, itemised loss
  loss        queries no stage in this lesson can fix: one
              shared content term drowned by denser chunks
              (h09), and zero shared content terms at all
              (h10) — the measured case for learned
              embeddings, which this stack does not have
  control     plain queries every stage must keep winning;
              a hybrid that breaks these is a regression,
              however clever its hard-set score

Expected answers are DOCUMENT ids: a stage wins a query when
any chunk of the expected document ranks first. Ranks and
MRR@10 per stage are printed by run_hybrid.py and re-derived
by validate.py check 18.
"""

HARD_QUERIES = [
    ("h01", "retention_years for support records", "ks-14", "exact"),
    ("h02", "severity three defect workaround", "ks-13", "exact"),
    ("h03", "escalation matrix first reviewer", "ks-15", "exact"),
    ("h04", "on-call rota first two weeks", "ks-05", "exact"),
    ("h05", "when do old incident records get thrown away", "ks-14", "keyword"),
    ("h06", "how long do we keep customer files before deleting them", "ks-11", "paraphrase"),
    ("h07", "who can overturn a refused refund", "ks-03", "fusion"),
    ("h08", "refund refused who can overturn the decision", "ks-03", "distractor"),
    ("h09", "how long do we keep incident files before binning them", "ks-14", "loss"),
    ("h10", "how quickly must someone respond when something breaks", "ks-06", "loss"),
    ("h11", "refund request within thirty days", "ks-01", "control"),
    ("h12", "incident acknowledged within fifteen minutes", "ks-06", "control"),
]
