#!/usr/bin/env python3
"""measure_harness.py -- Lesson 1.12 exercise harness.

    python3 measure_harness.py                  # grades solution/policy.py
    python3 measure_harness.py --policy policy.py

A policy is a module with:
  route(task) -> tier name
                  the routing decision for one workload task,
                  priced by running it over the lesson's
                  workload (../solution/measure_lab.py) through
                  the instrumentation -- a policy cannot grade
                  its own homework or quote its own prices.
  GOLDEN_CASES    [{id, input, expected}] -- the policy's own
                  golden set for the triage behaviour, graded
                  by running it against the reference behaviour
                  and the three planted regressions.

The three bars (the exercise README states them in prose):

  cost       the policy's measured cost over the workload is
             at most two-thirds of the naive all-premium
             baseline, AND every task's quality bar is met --
             a saving bought by missing a bar is not a saving,
             it is a downgrade with good PR.
  golden     the policy's golden set passes the correct
             behaviour: zero failures over its own cases.
  regression the policy's golden set catches ALL THREE planted
             regressions -- at least one failing case each.
             A suite that passes the correct behaviour but
             catches nothing guards nothing.

Exit code 0 iff all three bars are met.
"""

import argparse
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "solution"))

import measure  # noqa: E402
import measure_lab  # noqa: E402


def load_policy(path):
    spec = importlib.util.spec_from_file_location("policy", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def money(x):
    return "$%.4f" % x


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--policy", default=str(HERE / "solution"
                                            / "policy.py"))
    args = ap.parse_args()
    policy = load_policy(args.policy)

    print("policy under test: %s" % Path(args.policy).name)
    base_meter, _ = measure.run_workload(measure.naive_route,
                                         measure.BASELINE_NAME)
    base = base_meter.totals()
    meter, rows = measure.run_workload(policy.route,
                                       "policy-under-test")
    tot = meter.totals()
    limit = base["cost"] * 2.0 / 3.0
    saving = (1.0 - tot["cost"] / base["cost"]) * 100.0
    print("baseline (naive all-premium): %s over %d tasks"
          % (money(base["cost"]), base["calls"]))
    print("policy cost: %s (limit %s, saving %.1f%%), "
          "bars met %d of %d\n"
          % (money(tot["cost"]), money(limit), saving,
             tot["bars_met"], len(rows)))
    print("%-6s %-8s %7s %9s %s" % ("task", "tier", "quality",
                                    "cost", "bar"))
    for task, row in zip(measure_lab.WORKLOAD, rows):
        print("%-6s %-8s %7.2f %9s %s" % (
            task["id"], row["tier"], row["quality"],
            money(row["cost"]),
            "met" if row["bar_met"] else "MISSED"))
    print()

    cases = list(getattr(policy, "GOLDEN_CASES", []))
    good = measure.run_golden(measure_lab.reference_behaviour,
                              cases)
    print("golden set: %d case(s), %d failure(s) against the "
          "correct behaviour" % (len(cases), len(good)))
    caught, caught_counts = 0, []
    for name, fn, _dropped in measure_lab.REGRESSIONS:
        fails = measure.run_golden(fn, cases)
        caught_counts.append(len(fails))
        caught += 1 if fails else 0
        print("  regression %-16s caught by %d case(s)"
              % (name, len(fails)))
    print()

    bars = []
    bars.append(("cost",
                 "policy cost <= 2/3 of naive baseline, "
                 "every quality bar met",
                 "%s vs limit %s, %d of %d bars met"
                 % (money(tot["cost"]), money(limit),
                    tot["bars_met"], len(rows)),
                 tot["cost"] <= limit
                 and tot["bars_met"] == len(rows)))
    bars.append(("golden",
                 "golden set passes the correct behaviour",
                 "%d failures over %d cases"
                 % (len(good), len(cases)),
                 not good and len(cases) > 0))
    bars.append(("regression",
                 "golden set catches all 3 planted regressions",
                 "regressions caught %d of 3 (by %s)"
                 % (caught, "/".join(str(c)
                                      for c in caught_counts)),
                 caught == len(measure_lab.REGRESSIONS)))
    ok = True
    for name, desc, got, passed in bars:
        print("%-10s %-52s %-38s %s" % (name, desc, got,
                                        "PASS" if passed
                                        else "FAIL"))
        ok = ok and passed
    print()
    if ok:
        print("All 3 bars met: a third cheaper at the same "
              "quality bars, and tests that would have caught "
              "every planted regression.")
    else:
        n = sum(1 for b in bars if not b[3])
        print("%d of 3 bars missed. The failures above are the "
              "syllabus." % n)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
