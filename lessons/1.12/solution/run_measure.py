#!/usr/bin/env python3
"""run_measure.py -- Lesson 1.12 demonstration driver.

Sections:
  1. The unmeasured system: what the workload is, and what
     the naive all-premium policy spends on it
  2. The routing policy: measure@1.0.0, task by task
  3. The log: the structured records the policy run produced
  4. The golden set: the correct behaviour passes, and each
     planted regression is caught by name
  5. The shipped statement

Every number below is computed from measure_lab.py's tables
at runtime. Gold outcomes were authored with the fixtures,
before the runner (measure_lab.GOLDEN_CASES).
"""

import measure
import measure_lab

WORKLOAD = measure_lab.WORKLOAD


def line():
    print("=" * 72)


def money(x):
    return "$%.4f" % x


# ----------------------------------------------------------------------
line()
print("1. THE UNMEASURED SYSTEM -- the naive baseline")
line()
base_meter, base_rows = measure.run_workload(
    measure.naive_route, measure.BASELINE_NAME)
base = base_meter.totals()
print("""
  the workload: %d tasks (labels, extractions, summaries,
  drafts, reasoning over threads), each with its own minimum
  quality bar. Three tiers serve them -- sprout, atlas,
  oracle -- at $0.20 / $0.80 / $2.40 per 1k tokens.

  the naive policy is the one most systems actually run: the
  premium tier for everything, chosen once and never
  measured. It meets every bar. It should -- it never looks.

  naive all-premium baseline (oracle for all %d tasks):
    cost:        %s
    latency:     %d ms total (mean %d ms per call)
    mean quality: %.3f
    quality bars met: %d of %d
""" % (len(WORKLOAD), len(WORKLOAD), money(base["cost"]),
       base["latency_ms"], base["latency_ms"] // base["calls"],
       base["mean_quality"], base["bars_met"], len(WORKLOAD)))

# ----------------------------------------------------------------------
line()
print("2. THE ROUTING POLICY -- measure@1.0.0")
line()
pol_meter, pol_rows = measure.run_workload(
    measure.policy_route, measure.VERSION)
pol = pol_meter.totals()
saving = (1.0 - pol["cost"] / base["cost"]) * 100.0
print("""
  the policy: for each task, the cheapest tier whose measured
  quality meets THAT task's bar. Not the cheapest tier, not
  the average bar -- per task, cheapest first, bar always.
""")
print("  %-6s %-9s %-8s %7s %9s %8s" % ("task", "kind", "tier",
                                        "quality", "cost",
                                        "latency"))
for task, row in zip(WORKLOAD, pol_rows):
    print("  %-6s %-9s %-8s %7.2f %9s %7dms" % (
        task["id"], task["kind"], row["tier"], row["quality"],
        money(row["cost"]), row["latency_ms"]))
print("""
  measure@1.0.0 over the same %d tasks:
    cost:        %s  (saving %.1f%% vs the naive baseline)
    latency:     %d ms total (mean %d ms per call)
    mean quality: %.3f
    quality bars met: %d of %d -- every bar, per task

  the saving does not come from lowering quality. It comes
  from noticing that most tasks never needed the premium
  tier: their bars sit where a cheaper tier already scores
  above them. Two tasks (t06, t08) still route to oracle --
  their bars are where only the premium tier reaches, and
  the policy pays for them without argument.
""" % (len(WORKLOAD), money(pol["cost"]), saving,
       pol["latency_ms"], pol["latency_ms"] // pol["calls"],
       pol["mean_quality"], pol["bars_met"], len(WORKLOAD)))

# ----------------------------------------------------------------------
line()
print("3. THE LOG -- structured records, one per call")
line()
print("""
  every call in the policy run was recorded by the wrapper,
  not by the caller: one JSON object per call, fixed fields,
  summable by anyone with the log. First three records of
  %d:
""" % len(pol_meter.records))
for ln in pol_meter.json_lines().splitlines()[:3]:
    print("  " + ln)
print("""
  cost, latency, tier and bar_met are fields in the record,
  recorded at call time. A cost nobody logged cannot be
  audited later; a latency nobody logged cannot be regressed
  against. The log is the measurement.
""")

# ----------------------------------------------------------------------
line()
print("4. THE GOLDEN SET -- tests that can fail")
line()
good = measure.run_golden(measure_lab.reference_behaviour)
print("""
  %d golden cases for the triage behaviour (label, priority,
  needs-reply), expected outputs authored with the fixtures.

  correct behaviour: %d failures over %d cases -- %s
""" % (len(measure_lab.GOLDEN_CASES), len(good),
       len(measure_lab.GOLDEN_CASES),
       "PASS" if not good else "FAIL"))
print("  the three planted regressions, one dropped rule each:")
for name, fn, dropped in measure_lab.REGRESSIONS:
    fails = measure.run_golden(fn)
    ids = ", ".join(f["case_id"] for f in fails)
    print("    %-16s caught by %d case(s): %s (%s)"
          % (name, len(fails), ids, dropped))
print("""
  a golden set is only worth what it catches. Each regression
  is the shape a real refactor takes -- one branch quietly
  gone -- and each is caught by named cases, not by a vibe.
""")

# ----------------------------------------------------------------------
line()
print("5. THE SHIPPED STATEMENT")
line()
print("""
  SHIPPED: measure@1.0.0 = per-call instrumentation with
  structured JSON logging + cheapest-tier-at-bar routing +
  a golden-set runner, over the 1.11 perimeter.
    naive baseline: %s, %d ms, mean quality %.3f
    shipped policy: %s, %d ms, mean quality %.3f
    saving: %.1f%% of cost, at %d of %d quality bars met
    golden set: %d cases, correct behaviour clean, 3 of 3
    planted regressions caught

  what measurement does NOT do is also part of the spec: it
  does not set the bars (a human owns what quality is worth
  paying for), and it does not watch itself -- the log is
  only evidence if someone reads it, which is what Phase 1's
  capstone wires together.
""" % (money(base["cost"]), base["latency_ms"],
       base["mean_quality"], money(pol["cost"]),
       pol["latency_ms"], pol["mean_quality"], saving,
       pol["bars_met"], len(WORKLOAD),
       len(measure_lab.GOLDEN_CASES)))
