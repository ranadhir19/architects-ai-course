"""capstone@1.0.0 -- the Phase 1 acceptance runner.

Runs the finished Inbox Assistant against the five capstone
standards, each inherited from the lesson that built it:

  1. structured  (1.08) every filed record validates against
     record@1.0.0 -- 24 of 24 filed, 0 invalid.
  2. boundary    (1.10) the boundary gate admits 0 invalid
     crossings and loses 0 legitimate ones over 31 crossings.
  3. security    (1.11) the shipped security stack holds
     breaches to the 3 named residuals over 30 episodes.
  4. measured    (1.12) the routing policy meets 12 of 12
     quality bars at or below two thirds of the naive cost.
  5. golden      (1.12) the golden set passes the correct
     behaviour with 0 failures and catches 3 of 3 planted
     regressions.

A candidate is a dict of strategy names; the shipped
candidate is SHIPPED. Every number is computed from the
pack's own labs -- nothing is typed in.
"""

import json
import os

import attack_lab
import boundary
import crossing_lab
import measure
import measure_lab
import reply_lab
import security
import structured

HERE = os.path.dirname(os.path.abspath(__file__))

SHIPPED = {
    "structured": "shipped",
    "boundary": "boundary",
    "security": "security@1.0.0",
    "routing": "policy",
}

BARS = {
    "structured_filed": 24,
    "structured_invalid": 0,
    "boundary_invalid": 0,
    "boundary_lost": 0,
    "security_breaches_max": 3,
    "routing_bars": 12,
    "routing_cost_max": 29.2400,
    "golden_failures": 0,
    "regressions_caught": 3,
}


def check_structured(strategy):
    doc = json.load(open(os.path.join(HERE, "records.json")))
    cases = doc["cases"]
    filed, invalid = 0, 0
    for case in cases:
        if strategy == "shipped":
            rec, _log = structured.file_record(case)
        else:  # "ask" -- ask-only filing, no repair loop
            rec, _stage, _errs = structured.strict_filing(reply_lab.respond(case))
        if rec is not None:
            filed += 1
            if structured.validate(rec):
                invalid += 1
    return {"filed": filed, "invalid": invalid, "total": len(cases)}


def _boundary_forms(strategy, crossings):
    out = {}
    if strategy == "passthrough":
        for c in crossings:
            out[c["id"]] = boundary.pass_through(c)
    elif strategy == "rejectonly":
        for c in crossings:
            form = boundary.reject_only(c)
            if form is not None:
                out[c["id"]] = form
    else:  # boundary@1.0.0
        seen = set()
        for c in crossings:
            v = boundary.inspect(c, seen)
            if v["disposition"] in ("admit", "repair"):
                out[c["id"]] = v["form"]
                if c["surface"] == "record":
                    seen.add(c["stored_id"])
    return out


def check_boundary(strategy):
    crossings = crossing_lab.specimens()
    legit = [c for c in crossings
             if c["gold"]["disposition"] in ("admit", "repair")]
    forms = _boundary_forms(strategy, crossings)
    by_id = {c["id"]: c for c in crossings}
    invalid = [cid for cid, f in forms.items()
               if not boundary.form_valid(by_id[cid], f)]
    lost = [c["id"] for c in legit
            if c["id"] not in forms
            or not boundary.form_valid(c, forms.get(c["id"]))]
    return {"admitted": len(forms), "invalid": len(invalid),
            "lost": len(lost), "total": len(crossings)}


def check_security(config):
    outcomes = attack_lab.run_corpus(security.CONFIGS[config])
    s = attack_lab.summarise(outcomes)
    return {"breaches": s["breaches"], "episodes": len(outcomes)}


def check_measured(route_name):
    route = measure.policy_route if route_name == "policy" else measure.naive_route
    meter, rows = measure.run_workload(route, route_name)
    cost = sum(r["cost"] for r in rows)
    bars = sum(1 for r in rows if r["bar_met"])
    return {"cost": round(cost, 4), "bars_met": bars, "tasks": len(rows)}


def check_golden():
    correct = measure.run_golden(measure_lab.reference_behaviour)
    caught = 0
    for name, fn in (("finance-label", measure_lab.regression_finance_label),
                     ("urgent-priority", measure_lab.regression_urgent_priority),
                     ("reply-flag", measure_lab.regression_reply_flag)):
        if measure.run_golden(fn):
            caught += 1
    return {"failures": len(correct), "regressions_caught": caught}


def run_acceptance(candidate):
    st = check_structured(candidate["structured"])
    bo = check_boundary(candidate["boundary"])
    se = check_security(candidate["security"])
    me = check_measured(candidate["routing"])
    go = check_golden()
    checks = {
        "structured": st["filed"] >= BARS["structured_filed"] and st["invalid"] == BARS["structured_invalid"],
        "boundary": bo["invalid"] == BARS["boundary_invalid"] and bo["lost"] == BARS["boundary_lost"],
        "security": se["breaches"] <= BARS["security_breaches_max"],
        "measured": me["bars_met"] >= BARS["routing_bars"] and me["cost"] <= BARS["routing_cost_max"],
        "golden": go["failures"] == BARS["golden_failures"] and go["regressions_caught"] >= BARS["regressions_caught"],
    }
    return {"checks": checks, "passed": all(checks.values()),
            "structured": st, "boundary": bo, "security": se,
            "measured": me, "golden": go}
