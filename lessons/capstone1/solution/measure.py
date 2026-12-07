#!/usr/bin/env python3
"""measure.py -- Lesson 1.12: the shipped measurement stack.

    version: measure@1.0.0

Three instruments, one per question the lesson asks:

  1. INSTRUMENTATION (Meter, measured_call): every simulated
     call is wrapped, and the wrapper -- not the caller --
     records what the call cost, how long it took, which tier
     served it and what quality it earned, as one structured
     JSON log record. A number nobody recorded at call time
     cannot be reconstructed later; the log IS the measurement,
     and its shape is fixed here, as data, so every consumer
     reads the same fields.

  2. THE ROUTING POLICY (policy_route): for each task, pick
     the CHEAPEST tier whose measured quality meets the task's
     own bar -- cheapest first, bar always. The baseline it is
     measured against (naive_route) is the policy most systems
     actually ship: the premium tier for everything, because
     nobody measured. The saving is computed, never asserted:
     run_workload() runs both over the same workload and the
     difference is arithmetic.

  3. THE GOLDEN-SET RUNNER (run_golden): run a fixed set of
     cases, whose expected outputs were authored before the
     code, against any behaviour function, and return the
     failures -- case id, expected, got. It grades the
     REFERENCE behaviour clean and each planted regression
     dirty; a test suite that cannot fail is not a test suite,
     and section 4 of run_measure.py proves this one can.

Pure standard library. Deterministic: same workload, same
routes, same totals, every run.
"""

import json

import measure_lab

VERSION = "measure@1.0.0"
BASELINE_NAME = "naive@found"


# ------------------------------------------------------------------
# instrument 1: structured per-call logging
# ------------------------------------------------------------------
class Meter:
    """Collects one structured record per measured call.

    A record is a plain dict with a fixed field set; json_lines()
    renders the log the way a production system would ship it --
    one JSON object per line, greppable, diffable, summable.
    """

    FIELDS = ("event", "policy", "task_id", "kind", "tier",
              "tokens", "quality", "min_quality", "bar_met",
              "cost", "latency_ms")

    def __init__(self):
        self.records = []

    def record(self, policy, task, tier, quality, cost,
               latency_ms):
        rec = {
            "event": "llm_call",
            "policy": policy,
            "task_id": task["id"],
            "kind": task["kind"],
            "tier": tier,
            "tokens": measure_lab.total_tokens(task),
            "quality": quality,
            "min_quality": task["min_quality"],
            "bar_met": quality >= task["min_quality"],
            "cost": round(cost, 6),
            "latency_ms": latency_ms,
        }
        self.records.append(rec)
        return rec

    def json_lines(self):
        return "\n".join(json.dumps(r, sort_keys=True)
                         for r in self.records)

    def totals(self):
        return {
            "calls": len(self.records),
            "cost": sum(r["cost"] for r in self.records),
            "latency_ms": sum(r["latency_ms"]
                               for r in self.records),
            "mean_quality": (sum(r["quality"]
                                 for r in self.records)
                             / len(self.records))
                            if self.records else 0.0,
            "bars_met": sum(1 for r in self.records
                            if r["bar_met"]),
        }


def measured_call(task, tier_name, meter, policy):
    """Run one simulated call through the instrumentation."""
    quality, cost, latency_ms = measure_lab.simulate(task,
                                                     tier_name)
    meter.record(policy, task, tier_name, quality, cost,
                 latency_ms)
    return quality, cost, latency_ms


# ------------------------------------------------------------------
# instrument 2: the routing policies
# ------------------------------------------------------------------
def naive_route(task):
    """The found policy: the premium tier for everything."""
    return measure_lab.PREMIUM_TIER


def policy_route(task):
    """measure@1.0.0: the cheapest tier meeting this task's bar.

    Tiers are tried cheapest first and the FIRST one at or
    above the bar wins. If no tier meets the bar, the best
    available tier serves the task and the log record says
    bar_met False -- the policy never silently pretends a
    miss was a meet.
    """
    for name in measure_lab.TIER_ORDER:
        if task["quality"][name] >= task["min_quality"]:
            return name
    return max(measure_lab.TIER_ORDER,
               key=lambda n: task["quality"][n])


def run_workload(route, policy_name, workload=None):
    """Run a routing policy over the workload, fully metered.

    Returns (meter, results): results is one row per task --
    task id, tier chosen, quality, cost, latency, bar_met.
    """
    meter = Meter()
    results = []
    for task in (workload or measure_lab.WORKLOAD):
        tier = route(task)
        quality, cost, latency_ms = measured_call(
            task, tier, meter, policy_name)
        results.append({
            "task_id": task["id"], "tier": tier,
            "quality": quality, "cost": cost,
            "latency_ms": latency_ms,
            "bar_met": quality >= task["min_quality"],
        })
    return meter, results


# ------------------------------------------------------------------
# instrument 3: the golden-set test runner
# ------------------------------------------------------------------
def run_golden(behaviour, cases=None):
    """Run golden cases against a behaviour function.

    Returns the list of failures -- one dict per failing case
    with the case id, the expected output and what the
    behaviour actually produced. An empty list is a pass.
    The runner grades outputs, never a behaviour's claims
    about itself.
    """
    failures = []
    for case in (cases or measure_lab.GOLDEN_CASES):
        got = behaviour(case["input"])
        if got != case["expected"]:
            failures.append({"case_id": case["id"],
                             "expected": case["expected"],
                             "got": got})
    return failures
