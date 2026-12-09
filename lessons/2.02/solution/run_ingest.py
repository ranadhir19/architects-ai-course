"""Run the 2.02 ingestion pipeline and print the measured report.

Three measurements, all re-derived by validate.py check 16:
  1. chunk counts per strategy over the clean document set,
  2. the adversarial pack: every failure detected, none silent,
  3. retrieval per strategy: the 2.01 TF-IDF embedder over chunks,
     the five 2.01 probe queries scored by winning DOCUMENT
     (a hit is the right document, whichever chunk carried it).
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "2.01", "solution"))

import corpus          # lesson 2.01's corpus: QUERIES live here
import documents
import embeddings
import ingest


def retrieval_top1(chunks):
    triples = [(c.chunk_id, "", c.text) for c in chunks]
    emb = embeddings.Embedder(triples)
    vecs = embeddings.embed_corpus(emb, triples)
    by_chunk = {c.chunk_id: c.doc_id for c in chunks}
    hits = 0
    for _qid, query, want in corpus.QUERIES:
        ranked = embeddings.search(emb, vecs, query, top=1)
        if by_chunk[ranked[0][0]] == want:
            hits += 1
    return hits


def main():
    clean = [d[:4] for d in documents.DOCS]
    adv = [d[:4] for d in documents.ADV_DOCS]
    for strategy in ingest.STRATEGIES:
        chunks, reports = ingest.ingest(clean, strategy)
        ok = sum(1 for r in reports if r.status == "ok")
        print("strategy=%s chunks=%d docs_ok=%d/%d top1=%d/5"
              % (strategy, len(chunks), ok, len(reports),
                 retrieval_top1(chunks)))
    chunks, reports = ingest.ingest(clean + adv, "structural")
    detected = []
    for report, adv_doc in zip(reports[len(clean):], documents.ADV_DOCS):
        want = adv_doc[4]
        mark = "DETECTED" if want in report.issues else "MISSED"
        if want in report.issues:
            detected.append(want)
        print("adv %s want=%s got=%s %s"
              % (report.doc_id, want, ",".join(report.issues) or "-",
                 mark))
    print("adversarial detected=%d/%d silent=%d"
          % (len(detected), len(documents.ADV_DOCS),
             len(documents.ADV_DOCS) - len(detected)))
    prov = all(c.doc_id and c.strategy and c.index >= 0
               and c.char_start >= 0 for c in chunks)
    print("provenance complete=%s chunks=%d" % (prov, len(chunks)))


if __name__ == "__main__":
    main()
