"""Run the production review against the reviewed build and print
the shipped numbers (the same numbers the capstone README cites —
recompute them here; never trust the README)."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import service  # noqa: E402


def main():
    report = service.run_eval()
    tenant_of = {d["id"]: d["tenant"] for d in service.CORPUS}
    leaks = sum(
        1 for q, t in service.LEAK_PROBES
        for doc_id in service.retrieve(q, t, k=3)
        if tenant_of[doc_id] != t)
    allowed, _ = service.release_gate(report)
    trace = service.run_request("refund policy window", "acme")
    executed = [service.execute_purge(t, a)["executed"]
                for t, a in service.APPROVAL_PROBES]
    print("top1 %d/%d accuracy %.4f regression_caught %s leaks %d "
          "release_allowed %s spans %d/%d purge %s" % (
              report["top1_hits"], report["cases"],
              report["top1_accuracy"], report["regression_caught"],
              leaks, allowed, len(trace["spans"]),
              len(service.REQUIRED_SPANS), executed))
    return 0


if __name__ == "__main__":
    sys.exit(main())
