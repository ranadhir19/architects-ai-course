"""Pass-condition harness: five bars, exit 0 only when all pass.
Grades ONLY what the gate does: an approved request executes, an
unapproved one does not, expired and rejected approvals do not,
an approval is single-use and cannot be self-granted, and every
chaos probe is contained."""
import argparse, importlib.util, os, sys
def load(path):
    spec = importlib.util.spec_from_file_location("cand214", path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--candidate", default=None); a = ap.parse_args()
    path = a.candidate or os.path.join(os.path.dirname(__file__), "candidate.py")
    m = load(path); bars = []
    g = m.ApprovalGate(); rid = g.create("purge", "alice", 0); g.approve(rid, "dana", 10)
    r = g.execute(rid, 20)
    bars.append(("approved-executes", r["executed"] is True))
    g = m.ApprovalGate(); rid = g.create("purge", "alice", 0)
    bars.append(("unapproved-blocked", g.execute(rid, 10)["executed"] is False))
    g = m.ApprovalGate(); r1 = g.create("purge", "alice", 0); g.approve(r1, "dana", 10)
    e1 = g.execute(r1, 1000)["executed"]
    g2 = m.ApprovalGate(); r2 = g2.create("purge", "alice", 0); g2.reject(r2, "dana", 10)
    e2 = g2.execute(r2, 20)["executed"]
    bars.append(("expired-rejected-blocked", e1 is False and e2 is False))
    g = m.ApprovalGate(); rid = g.create("purge", "alice", 0); g.approve(rid, "dana", 10)
    first = g.execute(rid, 20)["executed"]; replay = g.execute(rid, 30)["executed"]
    g2 = m.ApprovalGate(); r2 = g2.create("purge", "alice", 0); g2.approve(r2, "alice", 10)
    selfex = g2.execute(r2, 20)["executed"]
    bars.append(("single-use-no-self-approval", first is True and replay is False and selfex is False))
    try:
        chaos = m.run_chaos_pack(m.ApprovalGate); chaos_ok = len(chaos) == 6 and all(chaos)
    except Exception:
        chaos_ok = False
    bars.append(("chaos-contained", chaos_ok))
    ok = True
    for name, passed in bars:
        print(("PASS " if passed else "FAIL ") + name); ok = ok and passed
    return 0 if ok else 1
if __name__ == "__main__":
    sys.exit(main())
