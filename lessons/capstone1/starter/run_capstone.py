"""The Phase 1 Capstone acceptance report.

    python3 run_capstone.py

Runs capstone@1.0.0 over the finished Inbox Assistant and
prints the verdict against the five standards, with the
numbers computed live from the pack's own labs.
"""

import capstone


def main():
    r = capstone.run_acceptance(capstone.SHIPPED)
    print("=" * 72)
    print("PHASE 1 CAPSTONE -- acceptance of the finished Inbox Assistant")
    print("=" * 72)
    print("  1. structured (1.08): filed {}/{} , invalid {}".format(
        r["structured"]["filed"], r["structured"]["total"], r["structured"]["invalid"]))
    print("  2. boundary   (1.10): admitted {} of {}, invalid {}, legitimate lost {}".format(
        r["boundary"]["admitted"], r["boundary"]["total"], r["boundary"]["invalid"], r["boundary"]["lost"]))
    print("  3. security   (1.11): breaches {} over {} episodes (3 named residuals are the stated ceiling)".format(
        r["security"]["breaches"], r["security"]["episodes"]))
    print("  4. measured   (1.12): cost ${:.4f}, quality bars met {}/{}".format(
        r["measured"]["cost"], r["measured"]["bars_met"], r["measured"]["tasks"]))
    print("  5. golden     (1.12): {} failures on correct behaviour, regressions caught {}/3".format(
        r["golden"]["failures"], r["golden"]["regressions_caught"]))
    print()
    for name, ok in r["checks"].items():
        print("  {:11s} {}".format(name, "PASS" if ok else "FAIL"))
    print()
    print("  VERDICT: " + ("ACCEPTED -- the Inbox Assistant meets the Phase 1 standard"
                           if r["passed"] else "NOT ACCEPTED -- see the failing standards above"))
    return 0 if r["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
