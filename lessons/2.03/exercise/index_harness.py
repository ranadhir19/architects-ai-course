"""Lesson 2.03 exercise harness — three bars, all measured.

  recall      the candidate's recall@10 against brute force
              over the 600-chunk scale corpus is at least 0.90
  latency     the candidate's median per-query latency is at
              most 0.50 times brute force's median, measured
              in the same run on the same machine
  probes      on the Knowledge Service's real chunks, the
              candidate's top-1 winning document matches brute
              force on at least 4 of the 5 probe questions

Usage: python3 index_harness.py [--candidate PATH]
Exit 0 only when all three bars are met.
"""

import argparse
import importlib.util
import os
import statistics
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "solution"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "2.01", "solution"))

import corpus
import embeddings
import chunks as ch
import vector_index as vi

RECALL_BAR = 0.90
LATENCY_RATIO_BAR = 0.50
PROBES_BAR = 4


def load_candidate(path):
    spec = importlib.util.spec_from_file_location("candidate", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def median_query_ms(index, queries, reps=15):
    per_query = []
    for _qid, query, _t in queries:
        times = []
        for _ in range(reps):
            t0 = time.perf_counter()
            index.search(query, top=10)
            times.append((time.perf_counter() - t0) * 1000.0)
        per_query.append(statistics.median(times))
    return statistics.median(per_query)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--candidate", default=os.path.join(HERE, "candidate.py"))
    args = ap.parse_args()
    cand = load_candidate(args.candidate)

    sc_emb = embeddings.Embedder([(i, "", x) for i, _t, x in ch.SCALE_CHUNKS])
    sc_items = [(i, "", x) for i, _t, x in ch.SCALE_CHUNKS]
    brute = vi.BruteForceIndex(sc_emb, sc_items)
    ann = cand.build(sc_emb, sc_items)
    recall = vi.recall_at_k(brute, ann, ch.QUERIES, k=10)
    b_ms = median_query_ms(brute, ch.QUERIES)
    a_ms = median_query_ms(ann, ch.QUERIES)
    ratio = a_ms / b_ms if b_ms else 999.0

    ks_emb = embeddings.Embedder([(i, "", x) for i, _d, x in ch.KS_CHUNKS])
    ks_items = [(i, "", x) for i, _d, x in ch.KS_CHUNKS]
    ks_brute = vi.BruteForceIndex(ks_emb, ks_items)
    ks_ann = cand.build(ks_emb, ks_items)
    by_chunk = {i: d for i, d, _x in ch.KS_CHUNKS}
    probes = 0
    for _qid, query, _want in corpus.QUERIES:
        b = ks_brute.search(query, top=1)
        a = ks_ann.search(query, top=1)
        if by_chunk[a[0][0]] == by_chunk[b[0][0]]:
            probes += 1

    ok = True
    for label, passed, detail in (
        ("recall", recall >= RECALL_BAR,
         "recall@10=%.4f (bar %.2f)" % (recall, RECALL_BAR)),
        ("latency", ratio <= LATENCY_RATIO_BAR,
         "median ms brute=%.3f candidate=%.3f ratio=%.3f (bar %.2f)"
         % (b_ms, a_ms, ratio, LATENCY_RATIO_BAR)),
        ("probes", probes >= PROBES_BAR,
         "KS top-1 agreement %d/5 (bar %d)" % (probes, PROBES_BAR)),
    ):
        print("%s %s — %s" % ("PASS" if passed else "FAIL", label, detail))
        ok = ok and passed
    print("OVERALL:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
