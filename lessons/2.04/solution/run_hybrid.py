"""Run the 2.04 stages and print the measured report.

Four stages over the Knowledge Service's sixteen chunks,
scored on the twelve-query hard set (queries.py) and the
five 2.01 probe questions:

  stage table   the rank of the expected document under the
                vector stage, BM25, reciprocal rank fusion,
                and the full hybrid (fusion + reranker)
  MRR@10        mean reciprocal rank of the expected
                document, per stage — the headline number
  agreement     mean top-10 set overlap between the vector
                stage and BM25: how much fusion even has to
                arbitrate
  probes        top-1 on the five 2.01 probe questions per
                stage — the no-regression floor
  itemised      every query whose hybrid rank differs from
                the vector stage's, named as a win or a loss

All numbers re-derived by validate.py check 18.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "2.01", "solution"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "2.03", "solution"))

import corpus
import embeddings
import chunks as ch
import vector_index as vi
import hybrid as hy
import queries as qs

BY_DOC = {i: d for i, d, _x in ch.KS_CHUNKS}
ITEMS = [(i, "", x) for i, _d, x in ch.KS_CHUNKS]


def rank_of(ranking, want_doc):
    for i, (cid, _s) in enumerate(ranking, 1):
        if BY_DOC[cid] == want_doc:
            return i
    return 99


def mrr(ranks):
    return sum(1.0 / r for r in ranks) / len(ranks) if ranks else 0.0


def main():
    emb = embeddings.Embedder(ITEMS)
    vec = vi.BruteForceIndex(emb, ITEMS)
    bm = hy.BM25Index(ITEMS)
    fused_only = hy.HybridSearch(emb, ITEMS, rerank=False)
    full = hy.HybridSearch(emb, ITEMS, rerank=True)
    stages = [("vector", lambda q: vec.search(q, top=10)),
              ("bm25", lambda q: bm.search(q, top=10)),
              ("fusion", lambda q: fused_only.search(q, top=10)),
              ("hybrid", lambda q: full.search(q, top=10))]
    ranks = {name: [] for name, _f in stages}
    overlaps = []
    print("KS chunks:", len(ch.KS_CHUNKS), "hard queries:", len(qs.HARD_QUERIES))
    print("%-4s %-8s %-10s %6s %6s %6s %6s" % ("id", "want", "family", "vector", "bm25", "fusion", "hybrid"))
    for qid, query, want, family in qs.HARD_QUERIES:
        row = []
        for name, fn in stages:
            r = rank_of(fn(query), want)
            ranks[name].append(r)
            row.append(r)
        v10 = {c for c, _s in vec.search(query, top=10)}
        b10 = {c for c, _s in bm.search(query, top=10)}
        overlaps.append(len(v10 & b10) / 10.0)
        print("%-4s %-8s %-10s %6d %6d %6d %6d" % (qid, want, family, *row))
    for name, _f in stages:
        rs = ranks[name]
        print("MRR@10 %-6s %.4f top-1 %d/%d" % (name, mrr(rs), sum(1 for r in rs if r == 1), len(rs)))
    print("mean top-10 overlap vector vs bm25: %.4f" % (sum(overlaps) / len(overlaps)))
    for name, fn in [("vector", lambda q: vec.search(q, top=1)),
                     ("hybrid", lambda q: full.search(q, top=1))]:
        hits = sum(1 for _q, q, w in corpus.QUERIES if BY_DOC[fn(q)[0][0]] == w)
        print("probes top-1 (%s): %d/5" % (name, hits))
    print("itemised vs the vector stage:")
    for (qid, _q, _w, family), rv, rh in zip(qs.HARD_QUERIES, ranks["vector"], ranks["hybrid"]):
        if rh < rv:
            print("  WIN  %s (%s): vector %d -> hybrid %d" % (qid, family, rv, rh))
        elif rh > rv:
            print("  LOSS %s (%s): vector %d -> hybrid %d" % (qid, family, rv, rh))
    lost = [(qid, rh) for (qid, _q, _w, _f), rh in zip(qs.HARD_QUERIES, ranks["hybrid"]) if rh > 1]
    print("queries the full hybrid still loses: " +
          ", ".join("%s at rank %d" % (q, r) for q, r in lost))


if __name__ == "__main__":
    main()
