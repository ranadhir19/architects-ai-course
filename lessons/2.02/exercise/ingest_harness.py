"""Lesson 2.02 exercise harness — three bars, all measured.

  detection   every adversarial failure is reported by name;
              no document fails silently (a report must exist
              for every input document)
  provenance  every chunk carries doc_id, index >= 0,
              char_start >= 0 and a known strategy
  retrieval   the candidate's chosen strategy, embedded with
              the 2.01 TF-IDF embedder, wins the right DOCUMENT
              on at least 4 of the 5 probe queries

Usage: python3 ingest_harness.py [--candidate PATH]
Exit 0 only when all three bars are met.
"""

import argparse
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "2.01", "solution"))

import corpus
import documents
import embeddings


def load_candidate(path):
    spec = importlib.util.spec_from_file_location("candidate", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--candidate", default=os.path.join(HERE, "candidate.py"))
    args = ap.parse_args()
    cand = load_candidate(args.candidate)
    clean = [d[:4] for d in documents.DOCS]
    adv = [d[:4] for d in documents.ADV_DOCS]
    failures = 0

    _chunks, reports = cand.run(clean + adv)
    by_id = {r["doc_id"]: r for r in reports}
    missed = []
    for adv_doc in documents.ADV_DOCS:
        rep = by_id.get(adv_doc[0])
        if rep is None or adv_doc[4] not in rep["issues"]:
            missed.append(adv_doc[0] + ":" + adv_doc[4])
    silent = [d[0] for d in clean + adv if d[0] not in by_id]
    if missed or silent:
        failures += 1
        print("FAIL detection missed=%s silent=%s"
              % (",".join(missed) or "-", ",".join(silent) or "-"))
    else:
        print("PASS detection 6/6 named, 0 silent")

    chunks, _reports = cand.run(clean)
    bad = [c for c in chunks
           if not c["doc_id"] or c["index"] < 0 or c["char_start"] < 0
           or c["strategy"] not in ("fixed", "sentence", "structural")]
    if bad:
        failures += 1
        print("FAIL provenance %d chunk(s) missing provenance" % len(bad))
    else:
        print("PASS provenance all %d chunks carry provenance" % len(chunks))

    triples = [("%s#%d" % (c["doc_id"], c["index"]), "", c["text"])
               for c in chunks]
    emb = embeddings.Embedder(triples)
    vecs = embeddings.embed_corpus(emb, triples)
    hits = 0
    for _qid, query, want in corpus.QUERIES:
        ranked = embeddings.search(emb, vecs, query, top=1)
        if ranked[0][0].split("#")[0] == want:
            hits += 1
    if hits >= 4:
        print("PASS retrieval top1=%d/5 strategy=%s" % (hits, cand.STRATEGY))
    else:
        failures += 1
        print("FAIL retrieval top1=%d/5 strategy=%s" % (hits, cand.STRATEGY))

    print("RESULT: %s" % ("PASS" if failures == 0 else "FAIL"))
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
