"""Run the 2.03 indexes and print the measured report.

Three measurements, all re-derived by validate.py check 17:
  1. correctness — on the Knowledge Service's real chunks
     (2.02's sentence output), both indexes answer the five
     2.01 probe questions with the same winning document;
  2. recall — IVF recall@10 against brute force over the
     600-chunk scale corpus, for nprobe 1, 2, 3, 4, 6;
  3. latency — median per-query wall time, brute vs the
     shipped IVF configuration, over the 24 held-out queries
     (25 repetitions each, median of medians).
"""

import os
import statistics
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "2.01", "solution"))

import corpus
import embeddings
import chunks as ch
import vector_index as vi

SHIPPED = {"n_clusters": 24, "nprobe": 3}
PROBE_SET = (1, 2, 3, 4, 6)


def median_query_ms(index, queries, reps=25):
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
    ks_emb = embeddings.Embedder([(i, "", x) for i, _d, x in ch.KS_CHUNKS])
    ks_items = [(i, "", x) for i, _d, x in ch.KS_CHUNKS]
    ks_brute = vi.BruteForceIndex(ks_emb, ks_items)
    ks_ivf = vi.IVFIndex(ks_emb, ks_items, n_clusters=4, nprobe=2)
    by_chunk = {i: d for i, d, _x in ch.KS_CHUNKS}
    print("KS chunks:", len(ch.KS_CHUNKS))
    for label, idx in (("brute", ks_brute), ("ivf", ks_ivf)):
        hits = 0
        for _qid, query, want in corpus.QUERIES:
            top = idx.search(query, top=1)
            if by_chunk[top[0][0]] == want:
                hits += 1
        print("KS probes top-1 (%s): %d/5" % (label, hits))

    sc_emb = embeddings.Embedder([(i, "", x) for i, _t, x in ch.SCALE_CHUNKS])
    sc_items = [(i, "", x) for i, _t, x in ch.SCALE_CHUNKS]
    brute = vi.BruteForceIndex(sc_emb, sc_items)
    print("scale chunks:", len(ch.SCALE_CHUNKS), "queries:", len(ch.QUERIES))
    for nprobe in PROBE_SET:
        ivf = vi.IVFIndex(sc_emb, sc_items,
                          n_clusters=SHIPPED["n_clusters"], nprobe=nprobe)
        r = vi.recall_at_k(brute, ivf, ch.QUERIES, k=10)
        print("recall@10 nprobe=%d: %.4f" % (nprobe, r))
    ivf = vi.IVFIndex(sc_emb, sc_items, **SHIPPED)
    r = vi.recall_at_k(brute, ivf, ch.QUERIES, k=10)
    b_ms = median_query_ms(brute, ch.QUERIES)
    a_ms = median_query_ms(ivf, ch.QUERIES)
    print("shipped config: n_clusters=%d nprobe=%d recall@10=%.4f"
          % (SHIPPED["n_clusters"], SHIPPED["nprobe"], r))
    print("median query ms: brute=%.3f ivf=%.3f ratio=%.3f"
          % (b_ms, a_ms, a_ms / b_ms if b_ms else 0.0))


if __name__ == "__main__":
    main()
