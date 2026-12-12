"""evaluator@1.0.0 — the Knowledge Service's eval harness
(lesson 2.06 solution).

2.05 built the service and reported three counts by hand.
This lesson builds the instrument that produces those
counts — and the ones the hand report never computed —
for any candidate service with the 2.05 interface
(build_service(items) -> .answer(query) / .retrieve(query)):

  retrieval metrics   over the eval set's answer-expected
      items: hit rate at 1 and at 3, MRR at 10, and recall
      at 5 (one relevant document per item, so recall at k
      is the fraction of items whose document is in the
      top k). Retrieval is judged on the ranked list alone,
      before generation gets a chance to hide a miss.
  answer metrics      groundedness (the fraction of
      non-abstained answers whose citations pass 2.05's
      verify_citations), citation validity (valid citation
      occurrences over all occurrences, checked by the
      service's own verifier contract), and abstention
      accuracy (correct abstentions over the abstain-
      expected items; correct answers over the answer-
      expected items).
  the judge           a deterministic local judge — no
      model, no API. It reads an answer the way a cheap
      automated grader does: key-term coverage plus
      citation verification, and calls the answer correct
      when both pass (or when an abstain-expected item was
      abstained). The harness then grades the JUDGE against
      the gold expectations: agreement, false passes and
      false fails. Its measured failure mode is the
      lesson's point about judges: it verifies that an
      answer is grounded in SOME chunk, never that the
      chunk is the one the question needed — so every
      grounded-but-wrong-topic answer (b04, m02, v04 on
      the shipped system) is a judge false pass.
  failure analysis    every metric that has a per-item
      verdict is also sliced by the five scenario classes
      (evalset.CLASSES). The overall number is the average
      of the slices; the slices are where the defects live.

Behaviour-correct (the gold verdict) for one item:
  answer-expected   not abstained, an acceptable document
                    cited, every key term present, no
                    forbidden term present
  abstain-expected  abstained

evaluate(service) -> report dict (see run_eval.py for the
printed form). Standard library only; the service under
test is 2.05's, imported from its solution folder.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "2.03", "solution"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "2.05", "solution"))

import chunks as _ch
import rag as _rag
import evalset as es

BY_DOC = {cid: d for cid, d, _t in _ch.KS_CHUNKS}
TOKENISE = _rag.tokenise


def build_shipped_service():
    """The system under test: 2.05's shipped service."""
    return _rag.build_service(list(_ch.KS_CHUNKS))


def _gold_correct(item, res):
    _iid, _q, _cls, expect, docs, terms, forbids = item
    toks = set(TOKENISE(res.get("answer", "")))
    if expect == "abstain":
        return bool(res.get("abstained"))
    if res.get("abstained"):
        return False
    cited_docs = {BY_DOC[c] for c in res.get("citations", []) if c in BY_DOC}
    return (any(d in cited_docs for d in docs)
            and all(t in toks for t in terms)
            and not any(f in toks for f in forbids))


def _judge_correct(item, res, service):
    """The deterministic local judge. It sees the answer,
    the item's key terms, and the citation verifier — the
    same evidence a cheap automated grader sees. It does
    NOT see the expected document: that is the point."""
    _iid, _q, _cls, expect, _docs, terms, forbids = item
    if res.get("abstained"):
        return expect == "abstain"
    if expect == "abstain":
        # An answer was given where none was wanted. The
        # judge can only check its grounding — and a
        # grounded answer passes it. (Measured failure
        # mode: see the report's judge section.)
        return bool(service.verify_citations(res))
    toks = set(TOKENISE(res.get("answer", "")))
    covered = all(t in toks for t in terms)
    clean = not any(f in toks for f in forbids)
    return covered and clean and bool(service.verify_citations(res))


def evaluate(service):
    rows = []
    for item in es.ITEMS:
        iid, query, cls, expect, docs, _terms, _forbids = item
        res = service.answer(query)
        ranked = service.retrieve(query, top=10)
        rank = None
        if expect == "answer":
            for i, (cid, _s) in enumerate(ranked, 1):
                if BY_DOC.get(cid) in docs:
                    rank = i
                    break
        rows.append({
            "item": item, "res": res, "rank": rank,
            "gold": _gold_correct(item, res),
            "judge": _judge_correct(item, res, service),
            "grounded": (not res.get("abstained"))
                        and bool(service.verify_citations(res)),
            "citations": len(res.get("citations", [])),
        })

    ans = [r for r in rows if r["item"][3] == "answer"]
    abst = [r for r in rows if r["item"][3] == "abstain"]

    def frac(num, den):
        return num / den if den else 0.0

    hit1 = frac(sum(1 for r in ans if r["rank"] == 1), len(ans))
    hit3 = frac(sum(1 for r in ans if r["rank"] is not None and r["rank"] <= 3),
                len(ans))
    mrr = frac(sum(1.0 / r["rank"] for r in ans if r["rank"] is not None),
               len(ans))
    rec5 = frac(sum(1 for r in ans if r["rank"] is not None and r["rank"] <= 5),
                len(ans))
    answered = [r for r in rows if not r["res"].get("abstained")]
    grounded_rate = frac(sum(1 for r in answered if r["grounded"]), len(answered))
    # Citation validity at occurrence level, checked here
    # independently: each cited chunk must exist and the
    # answer segment it follows must share a content term
    # with it (2.05's verifier contract, per occurrence).
    import re as _re
    texts = getattr(service, "text", {})
    occ = occ_valid = 0
    for r in answered:
        text = r["res"].get("answer", "")
        pos = 0
        for m in _re.finditer(r"\[([^\]]+)\]", text):
            occ += 1
            cid = m.group(1)
            if cid in texts and set(TOKENISE(text[pos:m.start()])) \
                    & set(TOKENISE(texts[cid])):
                occ_valid += 1
            pos = m.end()
    cit_valid = frac(occ_valid, occ)
    cit_occ = occ
    abst_acc = frac(sum(1 for r in abst if r["gold"]), len(abst))
    ans_acc = frac(sum(1 for r in ans if r["gold"]), len(ans))
    behaviour = frac(sum(1 for r in rows if r["gold"]), len(rows))

    judge_agree = frac(sum(1 for r in rows if r["judge"] == r["gold"]), len(rows))
    false_pass = [r["item"][0] for r in rows if r["judge"] and not r["gold"]]
    false_fail = [r["item"][0] for r in rows if not r["judge"] and r["gold"]]

    slices = {}
    for cls in es.CLASSES:
        part = [r for r in rows if r["item"][2] == cls]
        slices[cls] = (sum(1 for r in part if r["gold"]), len(part))

    # The naive metric: answer accuracy over the
    # answer-expected items only, top-1 hit rate beside it.
    # It never looks at an abstain-expected item — which is
    # exactly the blindness the exercise exploits.
    naive = {"answer_accuracy": ans_acc, "hit_at_1": hit1,
             "items_seen": len(ans), "items_total": len(rows)}

    return {
        "rows": rows,
        "retrieval": {"hit_at_1": hit1, "hit_at_3": hit3,
                      "mrr_at_10": mrr, "recall_at_5": rec5,
                      "items": len(ans)},
        "answers": {"grounded_rate": grounded_rate,
                    "citation_validity": cit_valid,
                    "citation_occurrences": cit_occ,
                    "citation_valid_occurrences": occ_valid,
                    "abstention_accuracy": abst_acc,
                    "answer_accuracy": ans_acc,
                    "behaviour_correct": behaviour},
        "judge": {"agreement": judge_agree, "false_pass": false_pass,
                  "false_fail": false_fail},
        "slices": slices,
        "naive": naive,
    }
