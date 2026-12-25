"""Pass-condition harness for the AIE 3.10 exercise.

Bars (all five, in one run, against the candidate's evaluate()):
  throughput-gain       continuous+paged throughput >= 1.35x static+contiguous
  p95-cut               continuous+paged p95 latency <= 0.65x static+contiguous
  paging-waste          paged reservation waste <= 5% while contiguous >= 8%
                        and at least 5x the paged waste
  failure-shown         contiguous allocation records >= 50 fragmentation
                        events (admission refused while total free space
                        would have fitted the slab), measured not asserted
  tuned-bound           the sweep's best feasible config meets the p95 bound
                        (260 steps) with throughput above the default
                        continuous+paged build
Usage: python3 serving_harness.py [--candidate PATH]  (default: candidate.py
beside this file - the naive static+contiguous build, which fails by design).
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
    base, good = r["static-contiguous"], r["continuous-paged"]
    cont = r["continuous-contiguous"]
    best = r["sweep_best"]
    bars = [
        ("throughput-gain", good["throughput_tok_per_step"] >= 1.35 * base["throughput_tok_per_step"],
         "continuous-paged {:.2f} vs static-contiguous {:.2f} tok/step".format(
             good["throughput_tok_per_step"], base["throughput_tok_per_step"])),
        ("p95-cut", good["p95_latency_steps"] <= 0.65 * base["p95_latency_steps"],
         "continuous-paged p95 {} vs static-contiguous p95 {} steps".format(
             good["p95_latency_steps"], base["p95_latency_steps"])),
        ("paging-waste", good["reservation_waste"] <= 0.05 and base["reservation_waste"] >= 0.08 and base["reservation_waste"] >= 5 * good["reservation_waste"],
         "paged reservation waste {:.2%} vs contiguous {:.2%}".format(
             good["reservation_waste"], base["reservation_waste"])),
        ("failure-shown", cont["frag_events"] >= 50,
         "continuous-contiguous fragmentation events {}".format(cont["frag_events"])),
        ("tuned-bound", best is not None and best["p95"] <= 260 and best["throughput"] > good["throughput_tok_per_step"],
         "sweep best {} p95 {} thr {:.2f}".format(
             (best["max_seqs"], best["block"]) if best else None,
             best["p95"] if best else -1, best["throughput"] if best else 0.0)),
    ]
    ok = True
    for name, passed, detail in bars:
        print(("PASS " if passed else "FAIL ") + name + "  " + detail); ok = ok and passed
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
