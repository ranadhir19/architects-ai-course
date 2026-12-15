"""Driver: the shipped service through the normal and incident workloads, measured."""
import importlib.util, os
import observability as ob

COMBOS = [("acme", "answer"), ("acme", "summary"), ("globex", "answer"), ("globex", "summary")]
REQUESTS = [{"tenant": t, "feature": f} for (t, f) in COMBOS for _ in range(3)]

def run_workload(mod, injected):
    svc = mod.Service(injected=injected)
    return [svc.handle(dict(r)) for r in REQUESTS]

def total_cost(traces):
    return sum(s.get("cost_micro", 0) for t in traces for s in t["spans"])

def measure(mod):
    normal = run_workload(mod, False)
    incident = run_workload(mod, True)
    spans_per = len(incident[0]["spans"]) if incident else 0
    try:
        slow = mod.find_slow_stage(incident)
    except Exception:
        slow = None
    try:
        leak = mod.find_cost_leak(incident)
    except Exception:
        leak = None
    try:
        attr = mod.attribute_costs(incident)
    except Exception:
        attr = {}
    expected = {t + "/" + f for (t, f) in COMBOS}
    attr_ok = set(attr) == expected and sum(attr.values()) == total_cost(incident) and total_cost(incident) > 0
    return (len(incident), spans_per, total_cost(normal), total_cost(incident),
            slow, leak, "ATTR_OK" if attr_ok else "ATTR_BAD")

def fmt(m):
    return " ".join(str(x) for x in m)

def load_found():
    path = os.path.join(os.path.dirname(__file__), "..", "exercise", "candidate.py")
    spec = importlib.util.spec_from_file_location("found212", path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

if __name__ == "__main__":
    print(fmt(measure(ob)))
    print(fmt(measure(load_found())))
