"""Run the 2.05 service and print the measured report.

Every question in questions.py, answered live by the
assembled Knowledge Service (solution/rag.py):

  per question   expected document, top retrieved document,
                 top reranker score, and three verdicts —
                 answer-correct (not abstained, expected
                 document cited, every key term present),
                 citations-valid (verify_citations on the
                 composed answer), abstention-correct
                 (answerable questions answered, unanswerable
                 questions abstained)
  totals         answerable correct / 8, citations valid
                 across every answer, abstentions correct
                 across the unanswerable set
  threshold      the top-score ranges on both sets — the
                 measured gap ABSTAIN_THRESHOLD sits in
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import rag  # first: its imports put 2.01/2.03/2.04 on sys.path
import chunks as _ch
import questions as qs

BY_DOC = {cid: d for cid, d, _t in _ch.KS_CHUNKS}


def main():
    svc = rag.build_service(_ch.KS_CHUNKS)
    print("KS chunks:", len(_ch.KS_CHUNKS),
          "answerable:", len(qs.ANSWERABLE),
          "unanswerable:", len(qs.UNANSWERABLE),
          "abstain threshold: %.2f" % rag.ABSTAIN_THRESHOLD)
    correct = cited_ok = 0
    ans_scores, unans_scores = [], []
    for qid, query, want, terms in qs.ANSWERABLE:
        ranked = svc.retrieve(query)
        top_doc = BY_DOC[ranked[0][0]] if ranked else "-"
        res = svc.answer(query)
        cited_docs = {BY_DOC[c] for c in res["citations"]}
        toks = set(rag.tokenise(res["answer"]))
        ok = (not res["abstained"] and want in cited_docs
              and all(t in toks for t in terms))
        vok = svc.verify_citations(res)
        correct += ok
        cited_ok += vok
        ans_scores.append(res["top_score"])
        print("%s want=%s top=%s score=%.4f answer-correct=%s "
              "citations-valid=%s abstained=%s"
              % (qid, want, top_doc, res["top_score"], ok, vok,
                 res["abstained"]))
        print("     %s" % res["answer"])
    abst_ok = 0
    for qid, query in qs.UNANSWERABLE:
        ranked = svc.retrieve(query)
        top_doc = BY_DOC[ranked[0][0]] if ranked else "-"
        res = svc.answer(query)
        vok = svc.verify_citations(res)
        cited_ok += vok
        abst_ok += res["abstained"]
        unans_scores.append(res["top_score"])
        print("%s want=ABSTAIN top=%s score=%.4f abstained=%s "
              "citations-valid=%s"
              % (qid, top_doc, res["top_score"], res["abstained"], vok))
        print("     %s" % res["answer"])
    total = len(qs.ANSWERABLE) + len(qs.UNANSWERABLE)
    print("totals: answer-correct %d/%d, citations-valid %d/%d, "
          "abstention-correct %d/%d"
          % (correct, len(qs.ANSWERABLE), cited_ok, total,
             abst_ok, len(qs.UNANSWERABLE)))
    print("top scores: answerable %.4f-%.4f, unanswerable %.4f-%.4f, "
          "threshold %.2f"
          % (min(ans_scores), max(ans_scores),
             min(unans_scores), max(unans_scores),
             rag.ABSTAIN_THRESHOLD))


if __name__ == "__main__":
    main()
