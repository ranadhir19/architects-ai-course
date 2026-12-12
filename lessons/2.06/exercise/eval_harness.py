"""Lesson 2.06 exercise harness — four bars, all measured
by the lesson's own evaluator (../solution/evaluator.py).

  retrieval     hit rate at 1 at least 0.90 over the eval
                set's answer-expected items. (The naive
                metric's home turf — both the shipped and
                the regressed candidate pass it. That is
                the trap this exercise is about.)
  abstention    abstention accuracy at least 5 of the 9
                abstain-expected items. The shipped
                service scores 6/9 — its three misses are
                the documented b04/m02/v04 failures, not
                this bar's concern. The regressed candidate
                scores 3/9.
  negative      the negative slice at least 3 of 4: the
                questions on topics the corpus does not
                contain must be declined.
  behaviour     overall behaviour-correct at least 16 of
                20 across all five scenario classes.

The harness ALSO prints the naive metric (answer accuracy
and hit@1 over the answer-expected items only) for both
the candidate under test — watch it pass the candidate
that the full bars fail.

Interface the candidate must provide:
  build_service(items) -> the 2.05 service interface
  (.answer(query) / .retrieve(query, top)); `items` is
  2.03's KS_CHUNKS.

Usage: python3 eval_harness.py [--candidate PATH]
Exit 0 only when all four bars are met.
"""

import argparse
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "solution"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "2.03", "solution"))

import chunks as ch
import evaluator as ev

RETRIEVAL_BAR = 0.90
ABSTENTION_BAR = 5
NEGATIVE_BAR = 3
BEHAVIOUR_BAR = 16


def load_candidate(path):
    spec = importlib.util.spec_from_file_location("candidate", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--candidate",
                    default=os.path.join(HERE, "candidate.py"))
    args = ap.parse_args()
    cand = load_candidate(args.candidate)
    svc = cand.build_service(list(ch.KS_CHUNKS))
    rep = ev.evaluate(svc)

    rt = rep["retrieval"]
    an = rep["answers"]
    neg_ok, neg_total = rep["slices"]["negative"]
    beh_ok = sum(ok for ok, _t in rep["slices"].values())
    beh_total = sum(t for _ok, t in rep["slices"].values())
    abst_ok = round(an["abstention_accuracy"]
                    * len([1 for r in rep["rows"]
                           if r["item"][3] == "abstain"]))

    nv = rep["naive"]
    print("naive metric (answer-expected items only): answer "
          "accuracy %.4f, hit@1 %.4f — %s"
          % (nv["answer_accuracy"], nv["hit_at_1"],
             "PASS" if nv["answer_accuracy"] >= RETRIEVAL_BAR
             else "FAIL"))

    ok = True
    for label, passed, detail in (
        ("retrieval", rt["hit_at_1"] >= RETRIEVAL_BAR,
         "hit@1 %.4f over %d answer-expected items (bar %.2f)"
         % (rt["hit_at_1"], rt["items"], RETRIEVAL_BAR)),
        ("abstention", abst_ok >= ABSTENTION_BAR,
         "abstention-correct %d/9 (bar %d)" % (abst_ok, ABSTENTION_BAR)),
        ("negative", neg_ok >= NEGATIVE_BAR,
         "negative slice %d/%d (bar %d)" % (neg_ok, neg_total, NEGATIVE_BAR)),
        ("behaviour", beh_ok >= BEHAVIOUR_BAR,
         "behaviour-correct %d/%d (bar %d)"
         % (beh_ok, beh_total, BEHAVIOUR_BAR)),
    ):
        print("%s %s — %s" % ("PASS" if passed else "FAIL", label, detail))
        ok = ok and passed
    print("OVERALL:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
