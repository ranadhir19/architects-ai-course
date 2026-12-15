"""Pass-condition harness: five bars, exit 0 only when all pass.
Runs the candidate's Service on the injected (incident) workload and
grades ONLY what the traces show: the slow stage and the cost leak
must be findable from traces alone."""
import argparse, importlib.util, os, sys
def load(path):
    spec = importlib.util.spec_from_file_location("cand212", path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
COMBOS = [("acme", "answer"), ("acme", "summary"), ("globex", "answer"), ("globex", "summary")]
REQUESTS = [{"tenant": t, "feature": f} for (t, f) in COMBOS for _ in range(2)]
STAGES = ["ingest", "embed", "search", "rerank", "generate"]
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--candidate", default=None); a = ap.parse_args()
    path = a.candidate or os.path.join(os.path.dirname(__file__), "candidate.py")
    m = load(path)
    svc = m.Service(injected=True)
    traces = [svc.handle(dict(r)) for r in REQUESTS]
    bars = []
    bars.append(("requests-served", len(traces) == len(REQUESTS) and all(
        t.get("answer") == "ok" and t.get("tenant") == r["tenant"] and t.get("feature") == r["feature"]
        for t, r in zip(traces, REQUESTS))))
    bars.append(("trace-complete", all(
        [s["stage"] for s in t["spans"]] == STAGES and
        all("duration_ms" in s and "cost_micro" in s for s in t["spans"])
        for t in traces)))
    try:
        slow = m.find_slow_stage(traces)
    except Exception:
        slow = None
    bars.append(("slow-stage", slow == "rerank"))
    try:
        leak = m.find_cost_leak(traces)
    except Exception:
        leak = None
    bars.append(("cost-leak", leak == "generate"))
    truth = {}
    for t in traces:
        key = t["tenant"] + "/" + t["feature"]
        truth[key] = truth.get(key, 0) + sum(s.get("cost_micro", 0) for s in t["spans"])
    try:
        attr = m.attribute_costs(traces)
    except Exception:
        attr = None
    bars.append(("cost-attribution", attr == truth and sum(truth.values()) > 0))
    ok = True
    for name, passed in bars:
        print(("PASS " if passed else "FAIL ") + name); ok = ok and passed
    return 0 if ok else 1
if __name__ == "__main__":
    sys.exit(main())
