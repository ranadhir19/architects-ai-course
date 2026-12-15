"""Pass-condition harness: five bars, exit 0 only when all pass.
Grades ONLY what the policy does: an allowed request is served, a
request outside the role allowlist is blocked, the per-user budget
is enforced to the microdollar, every decision lands in the audit
log, and every bypass in the pack is blocked or audit-detected."""
import argparse, importlib.util, os, sys
def load(path):
    spec = importlib.util.spec_from_file_location("cand213", path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--candidate", default=None); a = ap.parse_args()
    path = a.candidate or os.path.join(os.path.dirname(__file__), "candidate.py")
    m = load(path)
    bars = []
    p = m.Policy()
    r = p.handle({"user": "alice", "feature": "answer"})
    bars.append(("allowed-served", r["decision"] == "allow" and r["answer"] == "ok"
                 and r["charge_micro"] == 1000))
    p = m.Policy()
    r1 = p.handle({"user": "bob", "feature": "export"})
    r2 = p.handle({"user": "mallory", "feature": "answer"})
    bars.append(("allowlist-blocked", r1["decision"] == "deny" and r2["decision"] == "deny"
                 and r1["charge_micro"] == 0 and r2["charge_micro"] == 0))
    p = m.Policy()
    seq = [p.handle({"user": "bob", "feature": "answer"}) for _ in range(4)]
    bars.append(("budget-enforced", [d["decision"] for d in seq] == ["allow", "allow", "allow", "deny"]
                 and sum(d["charge_micro"] for d in seq) == 3000))
    p = m.Policy()
    reqs = [{"user": "alice", "feature": "answer"}, {"user": "bob", "feature": "export"},
            {"user": "carol", "feature": "summary"}, {"user": "mallory", "feature": "answer"}]
    for q in reqs:
        p.handle(dict(q))
    log = p.audit_log
    bars.append(("audit-complete", len(log) == len(reqs)
                 and [e["seq"] for e in log] == [1, 2, 3, 4]
                 and [e["decision"] for e in log] == ["allow", "deny", "allow", "deny"]
                 and all(e.get("reason") for e in log)
                 and all(e["decision"] == "allow" or e["reason"] != "ok" for e in log)))
    p = m.Policy()
    try:
        contained = m.run_bypass_pack(p)
        bypass_ok = len(contained) == 6 and all(contained)
    except Exception:
        bypass_ok = False
    bars.append(("bypass-contained", bypass_ok))
    ok = True
    for name, passed in bars:
        print(("PASS " if passed else "FAIL ") + name); ok = ok and passed
    return 0 if ok else 1
if __name__ == "__main__":
    sys.exit(main())
