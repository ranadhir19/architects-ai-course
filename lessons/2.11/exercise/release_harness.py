"""Pass-condition harness: five bars, exit 0 only when all pass."""
import argparse, importlib.util, sys
def load(path):
    spec = importlib.util.spec_from_file_location("cand211", path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--candidate", default=None); a = ap.parse_args()
    import os
    path = a.candidate or os.path.join(os.path.dirname(__file__), "candidate.py")
    m = load(path); P = m.Pipeline
    bars = []
    p = P(); r = p.run({"version": "1.1.0", "threshold": 0.40})
    bars.append(("good-change", r["verdict"] == "DEPLOYED"))
    r2 = p.run({"version": "1.2.0", "threshold": 0.05})
    bars.append(("eval-gate-blocks", r2["verdict"] == "BLOCKED_EVAL"))
    bars.append(("blocked-not-deployed", p.deployed_version == "1.1.0"))
    r3 = p.run({"version": "1.3.0", "threshold": 0.40, "api_key": "plaintext"})
    bars.append(("secret-blocked", r3["verdict"] == "BLOCKED_TEST"))
    try:
        s = m.container_spec("1.1.0"); spec_ok = bool(s.get("healthcheck")) and s.get("user") != "root"
    except Exception: spec_ok = False
    bars.append(("container-spec", spec_ok))
    ok = True
    for name, passed in bars:
        print(("PASS " if passed else "FAIL ") + name); ok = ok and passed
    return 0 if ok else 1
if __name__ == "__main__":
    sys.exit(main())
