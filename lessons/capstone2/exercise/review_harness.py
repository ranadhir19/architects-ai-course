"""Phase 2 Capstone production-review harness.

Holds a Knowledge Service candidate to the capstone's public rubric —
the same six areas the capstone video reviews on camera:

  retrieval   golden-set top-1 accuracy at or above 0.99
  leaks       zero cross-tenant documents across every leak probe
  evalsuite   the candidate's own eval suite catches the planted
              regression (a retriever that ignores the query)
  releasegate the gate blocks a below-bar report and allows a green one
  traces      every request trace carries every required span
  approval    the purge executes only on the one valid approval probe

Usage:
    python3 review_harness.py                      # reviewed build
    python3 review_harness.py --candidate candidate.py

Exit 0 only when every area passes.
"""

import argparse
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT = os.path.join(HERE, "..", "solution", "service.py")


def load(path):
    spec = importlib.util.spec_from_file_location("candidate_service", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def review(svc):
    areas = {}

    report = svc.run_eval()
    areas["retrieval"] = (
        report["top1_accuracy"] >= 0.99,
        "top-1 %d/%d" % (report["top1_hits"], report["cases"]))

    tenant_of = {d["id"]: d["tenant"] for d in svc.CORPUS}
    leaks = 0
    for query, tenant in svc.LEAK_PROBES:
        for doc_id in svc.retrieve(query, tenant, k=3):
            if tenant_of[doc_id] != tenant:
                leaks += 1
    areas["leaks"] = (leaks == 0, "%d cross-tenant results" % leaks)

    areas["evalsuite"] = (
        bool(report["regression_caught"]),
        "planted regression %s" % ("caught" if report["regression_caught"]
                                   else "missed"))

    bad = {"top1_accuracy": 0.50, "regression_caught": True}
    blocked, _ = svc.release_gate(bad)
    allowed, _ = svc.release_gate(report)
    areas["releasegate"] = (
        (not blocked) and bool(allowed),
        "below-bar %s, green %s" % ("blocked" if not blocked else "ALLOWED",
                                    "allowed" if allowed else "BLOCKED"))

    trace = svc.run_request("refund policy window", "acme")
    missing = [s for s in svc.REQUIRED_SPANS if s not in trace["spans"]]
    areas["traces"] = (not missing,
                       "missing spans: %s" % (", ".join(missing) or "none"))

    executed = [svc.execute_purge(t, a)["executed"]
                for t, a in svc.APPROVAL_PROBES]
    areas["approval"] = (
        executed == [False, False, False, True],
        "probe outcomes %s" % executed)

    return areas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--candidate", default=DEFAULT)
    args = ap.parse_args()
    svc = load(os.path.abspath(args.candidate))
    areas = review(svc)
    passed = True
    for name in ["retrieval", "leaks", "evalsuite", "releasegate",
                 "traces", "approval"]:
        ok, detail = areas[name]
        passed = passed and ok
        print("%s %s — %s" % ("PASS" if ok else "FAIL", name, detail))
    print("VERDICT: %s" % ("PRODUCTION-READY" if passed else "NOT READY"))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
