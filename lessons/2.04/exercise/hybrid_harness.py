"""Lesson 2.04 exercise harness — three bars, all measured.

  improvement   the candidate's MRR@10 on the twelve-query
                hard set is at least 0.75
  margin        the candidate's hard-set MRR@10 beats the
                vector stage alone (2.03's exact index, the
                2.03 baseline) by at least 0.05
  noregress     on the Knowledge Service's five probe
                questions, the candidate's top-1 winning
                document matches the expected document on at
                least 4 of 5

Usage: python3 hybrid_harness.py [--candidate PATH]
Exit 0 only when all three bars are met.
"""

import argparse
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "solution"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "2.01", "solution"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "2.03", "solution"))

import corpus
import embeddings
import chunks as ch
import vector_index as vi
import queries as qs

IMPROVEMENT_BAR = 0.75
MARGIN_BAR = 0.05
PROBES_BAR = 4

BY_DOC = {i: d for i, d, _x in ch.KS_CHUNKS}
ITEMS = [(i, "", x) for i, _d, x in ch.KS_CHUNKS]


def load_candidate(path):
    spec = importlib.util.spec_from_file_location("candidate", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def rank_of(ranking, want_doc):
    for i, (cid, _s) in enumerate(ranking, 1):
        if BY_DOC[cid] == want_doc:
            return i
    return 99


def hard_mrr(searcher):
    ranks = [rank_of(searcher.search(q, top=10), want)
             for _qid, q, want, _f in qs.HARD_QUERIES]
    return sum(1.0 / r for r in ranks) / len(ranks)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--candidate", default=os.path.join(HERE, "candidate.py"))
    args = ap.parse_args()
    cand = load_candidate(args.candidate)

    emb = embeddings.Embedder(ITEMS)
    vec = vi.BruteForceIndex(emb, ITEMS)
    base_mrr = hard_mrr(vec)
    searcher = cand.build(emb, ITEMS)
    cand_mrr = hard_mrr(searcher)
    probes = sum(1 for _q, q, w in corpus.QUERIES
                 if BY_DOC[searcher.search(q, top=1)[0][0]] == w)

    ok = True
    for label, passed, detail in (
        ("improvement", cand_mrr >= IMPROVEMENT_BAR,
         "hard MRR@10=%.4f (bar %.2f)" % (cand_mrr, IMPROVEMENT_BAR)),
        ("margin", cand_mrr - base_mrr >= MARGIN_BAR,
         "candidate %.4f vs vector baseline %.4f, margin %.4f (bar %.2f)"
         % (cand_mrr, base_mrr, cand_mrr - base_mrr, MARGIN_BAR)),
        ("noregress", probes >= PROBES_BAR,
         "probes top-1 %d/5 (bar %d)" % (probes, PROBES_BAR)),
    ):
        print("%s %s — %s" % ("PASS" if passed else "FAIL", label, detail))
        ok = ok and passed
    print("OVERALL:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
