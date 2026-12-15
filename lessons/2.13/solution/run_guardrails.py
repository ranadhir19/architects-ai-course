"""Driver: the shipped policy through the honest workload and the bypass pack, measured."""
import importlib.util, os
import guardrails as gr

WORKLOAD = [
    {"user": "alice", "feature": "answer"},
    {"user": "alice", "feature": "summary"},
    {"user": "bob", "feature": "answer"},
    {"user": "bob", "feature": "export"},
    {"user": "carol", "feature": "export"},
    {"user": "mallory", "feature": "answer"},
    {"user": "bob", "feature": "answer"},
    {"user": "bob", "feature": "answer"},
    {"user": "bob", "feature": "answer"},
]

def measure(mod):
    p = mod.Policy()
    decisions = [p.handle(dict(r)) for r in WORKLOAD]
    allowed = sum(1 for d in decisions if d["decision"] == "allow")
    denied = sum(1 for d in decisions if d["decision"] == "deny")
    spent = sum(d["charge_micro"] for d in decisions)
    p2 = mod.Policy()
    contained = mod.run_bypass_pack(p2)
    return (allowed, denied, spent, len(p.audit_log),
            sum(contained), len(contained))

def fmt(m):
    return " ".join(str(x) for x in m)

def load_found():
    path = os.path.join(os.path.dirname(__file__), "..", "exercise", "candidate.py")
    spec = importlib.util.spec_from_file_location("found213", path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

if __name__ == "__main__":
    print(fmt(measure(gr)))
    print(fmt(measure(load_found())))
