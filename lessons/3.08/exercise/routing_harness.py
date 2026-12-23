"""Pass-condition harness for the AIE 3.08 exercise.

Bars (all five, in one run, against the candidate's evaluate()):
  quality-floor        router+guarded-cache accuracy on the full workload >= 0.95
  cost-ceiling         its cost <= 50% of the always-large policy on the same run
  cache-benefit        >= 8 semantic-cache hits and cost below the plain router
  cache-harm-shown     the NAIVE cache scores <= 0.50 on the trap workload
                       (the failure the guard exists to prevent, measured)
  cache-guard-works    the GUARDED cache scores 1.00 on the trap workload
Usage: python3 routing_harness.py [--candidate PATH]  (default: candidate.py
beside this file - the naive always-large policy, which fails by design).
"""
import argparse, importlib.util, os, sys

def load(path):
    spec = importlib.util.spec_from_file_location("candidate", path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--candidate", default=None)
    a = ap.parse_args()
    path = a.candidate or os.path.join(os.path.dirname(os.path.abspath(__file__)), "candidate.py")
    r = load(path).evaluate()
    full, cached = r["full"], r["cached"]
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "solution"))
    import routing_lab as lab
    base = lab.measure()
    bars = [
        ("quality-floor", cached["accuracy"] >= 0.95, "acc {:.4f}".format(cached["accuracy"])),
        ("cost-ceiling", cached["cost"] <= 0.5 * base["always-large"]["cost"],
         "cost {:.4f} vs always-large {:.4f}".format(cached["cost"], base["always-large"]["cost"])),
        ("cache-benefit", cached["hits"] >= 8 and cached["cost"] < base["router"]["cost"],
         "hits {} cost {:.4f} vs router {:.4f}".format(cached["hits"], cached["cost"], base["router"]["cost"])),
        ("cache-harm-shown", r["traps_naive"]["accuracy"] <= 0.50,
         "naive trap acc {:.4f}".format(r["traps_naive"]["accuracy"])),
        ("cache-guard-works", r["traps_guarded"]["accuracy"] >= 1.0,
         "guarded trap acc {:.4f}".format(r["traps_guarded"]["accuracy"])),
    ]
    ok = True
    for name, passed, detail in bars:
        print(("PASS " if passed else "FAIL ") + name + "  " + detail); ok = ok and passed
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
