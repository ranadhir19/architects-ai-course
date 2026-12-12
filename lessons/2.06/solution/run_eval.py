"""Run the 2.06 eval harness against the shipped 2.05
service and print the measured report.

Sections: per-item verdicts (gold and judge side by side),
retrieval metrics, answer metrics, the judge graded
against gold, the five scenario-class slices, and the
naive metric printed last — deliberately, so the reader
sees what it cannot see.

Usage: python3 run_eval.py [--service shipped|found]
The "found" variant evaluates the exercise's regressed
candidate (see ../exercise/candidate.py) with the same
harness, for the on-camera comparison.
"""

import argparse
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import evaluator as ev
import evalset as es


def load_found():
    path = os.path.join(HERE, "..", "exercise", "candidate.py")
    spec = importlib.util.spec_from_file_location("found_candidate", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    import chunks as _ch
    return mod.build_service(list(_ch.KS_CHUNKS))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--service", default="shipped",
                    choices=("shipped", "found"))
    args = ap.parse_args()
    svc = ev.build_shipped_service() if args.service == "shipped" \
        else load_found()
    rep = ev.evaluate(svc)

    print("eval set: %d items (%d answer-expected, %d abstain-expected), "
          "classes: %s"
          % (len(es.ITEMS), len(es.ANSWER_ITEMS), len(es.ABSTAIN_ITEMS),
             ", ".join(es.CLASSES)))
    print("service under test: %s" % args.service)
    print()
    print("%-5s %-12s %-8s %6s %-6s %-6s %s"
          % ("id", "class", "expect", "rank", "gold", "judge", "top"))
    for r in rep["rows"]:
        iid, _q, cls, expect, _d, _t, _f = r["item"]
        rank = str(r["rank"]) if r["rank"] is not None else "-"
        print("%-5s %-12s %-8s %6s %-6s %-6s %.4f"
              % (iid, cls, expect, rank,
                 "PASS" if r["gold"] else "FAIL",
                 "PASS" if r["judge"] else "FAIL",
                 r["res"].get("top_score", 0.0)))
    print()
    rt = rep["retrieval"]
    print("retrieval (over %d answer-expected items): hit@1 %.4f, "
          "hit@3 %.4f, MRR@10 %.4f, recall@5 %.4f"
          % (rt["items"], rt["hit_at_1"], rt["hit_at_3"],
             rt["mrr_at_10"], rt["recall_at_5"]))
    an = rep["answers"]
    print("answers: behaviour-correct %.4f, answer accuracy %.4f, "
          "abstention accuracy %.4f"
          % (an["behaviour_correct"], an["answer_accuracy"],
             an["abstention_accuracy"]))
    print("answers: grounded %.4f of answered, citations valid %d/%d "
          "occurrences (%.4f)"
          % (an["grounded_rate"], an["citation_valid_occurrences"],
             an["citation_occurrences"], an["citation_validity"]))
    jd = rep["judge"]
    print("judge: agreement with gold %.4f, false passes %s, "
          "false fails %s"
          % (jd["agreement"], ",".join(jd["false_pass"]) or "none",
             ",".join(jd["false_fail"]) or "none"))
    print("slices (behaviour-correct by scenario class):")
    for cls in es.CLASSES:
        ok, total = rep["slices"][cls]
        print("  %-12s %d/%d" % (cls, ok, total))
    nv = rep["naive"]
    print("naive metric (answer-expected items only, %d of %d items): "
          "answer accuracy %.4f, hit@1 %.4f"
          % (nv["items_seen"], nv["items_total"],
             nv["answer_accuracy"], nv["hit_at_1"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
