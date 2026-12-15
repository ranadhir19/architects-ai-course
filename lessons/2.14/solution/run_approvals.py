"""Driver: a review-queue workload, measured. Prints one line:
created approved rejected expired escalated executed chaos_contained chaos_total"""
import importlib.util, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
def load_found():
    p = os.path.join(HERE, "..", "exercise", "candidate.py")
    return load("found214", p)
def measure(mod):
    g = mod.ApprovalGate()
    r1 = g.create("purge", "alice", 0); g.approve(r1, "dana", 10); ex1 = g.execute(r1, 20)["executed"]
    r2 = g.create("export-delete", "bob", 0); g.reject(r2, "dana", 10)
    r3 = g.create("purge", "alice", 0)
    r4 = g.create("purge", "bob", 0); g.tick(150); g.approve(r4, "erin", 160); ex4 = g.execute(r4, 170)["executed"]
    g.tick(1000)
    states = [r["state"] for r in g.requests.values()]
    chaos = mod.run_chaos_pack(mod.ApprovalGate)
    return {"created": len(g.requests), "approved": sum(1 for q in g.queue if q["event"] == "approved"),
        "rejected": sum(1 for q in g.queue if q["event"] == "rejected"),
        "expired": states.count("expired"), "escalated": sum(1 for q in g.queue if q["event"] == "escalated"),
        "executed": len(g.executed), "chaos": sum(chaos), "chaos_total": len(chaos), "queue": len(g.queue)}
def fmt(m):
    return "%d %d %d %d %d %d %d %d" % (m["created"], m["approved"], m["rejected"], m["expired"], m["escalated"], m["executed"], m["chaos"], m["chaos_total"])
if __name__ == "__main__":
    shipped = load("ship214", os.path.join(HERE, "approvals.py"))
    print(fmt(measure(shipped)))
    print(fmt(measure(load_found())))
