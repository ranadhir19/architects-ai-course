"""Pass-condition harness: five bars, exit 0 only when all pass.
Grades ONLY what the two patterns do on the shared suite: both
succeed on stable tasks with the plan cheaper in policy calls;
ReAct alone survives the volatile class; both patterns fail the
trap class; traces carry the evidence each pattern promises; and
the suite is complete and deterministic across two runs."""
import argparse, importlib.util, os, sys


def load(path):
    spec = importlib.util.spec_from_file_location("cand301", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--candidate", default=None)
    a = ap.parse_args()
    path = a.candidate or os.path.join(os.path.dirname(__file__),
                                       "candidate.py")
    m = load(path)
    s = m.run_suite()
    bc = s["by_class"]
    bars = []
    st = bc["stable"]
    bars.append(("stable-plan-cheaper",
                 st["react_success"] == st["n"] == 4
                 and st["plan_success"] == 4
                 and st["plan_calls"] < st["react_calls"]))
    vo = bc["volatile"]
    bars.append(("volatile-react-adapts",
                 vo["react_success"] == vo["n"] == 4
                 and vo["plan_success"] == 0))
    tr = bc["trap"]
    bars.append(("trap-both-fail",
                 tr["react_success"] == 0 and tr["plan_success"] == 0
                 and tr["n"] == 4))
    trace_ok = True
    for row in s["tasks"]:
        kinds = [e["kind"] for e in row["react"]["trace"]]
        if not kinds or kinds[0] != "thought":
            trace_ok = False
        for i, k in enumerate(kinds):
            if k == "action" and (i == 0 or kinds[i - 1] != "thought"
                                  or i + 1 >= len(kinds)
                                  or kinds[i + 1] != "observation"):
                trace_ok = False
        pk = [e["kind"] for e in row["plan"]["trace"]]
        if not pk or pk[0] != "plan" or pk.count("plan") != 1 \
                or "replan" in pk or "thought" in pk:
            trace_ok = False
    bars.append(("trace-evidence", trace_ok))
    s2 = m.run_suite()
    strip = lambda x: [{**r, "react": {k: v for k, v in r["react"].items()},
                        "plan": {k: v for k, v in r["plan"].items()}}
                       for r in x["tasks"]]
    bars.append(("suite-deterministic-complete",
                 s["totals"]["n"] == 12
                 and all(bc[c]["n"] == 4
                         for c in ("stable", "volatile", "trap"))
                 and strip(s) == strip(s2)
                 and s["by_class"] == s2["by_class"]))
    ok = True
    for name, passed in bars:
        print(("PASS " if passed else "FAIL ") + name)
        ok = ok and passed
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
