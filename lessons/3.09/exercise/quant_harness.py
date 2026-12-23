"""Pass-condition harness for the AIE 3.09 exercise.

Bars (all five, in one run, against the candidate's evaluate()):
  quality-int8          INT8 per-row accuracy >= 0.99 (lossless at task level)
  quality-int4-row      INT4 per-row accuracy >= 0.90 (the deployable INT4)
  memory-int4           INT4 per-row memory <= 30% of the FP32 memory
  failure-shown         INT4 global-scale accuracy <= 0.60 (the naive failure,
                        measured, not asserted)
  fix-verified          INT4 per-row beats INT4 global by >= 8 correct tasks
Usage: python3 quant_harness.py [--candidate PATH]  (default: candidate.py
beside this file - the naive global-scale-only build, which fails by design).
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
    i8, i4, g, f = r["int8-row"], r["int4-row"], r["int4-global"], r["fp32"]
    bars = [
        ("quality-int8", i8["accuracy"] >= 0.99, "int8-row acc {:.4f}".format(i8["accuracy"])),
        ("quality-int4-row", i4["accuracy"] >= 0.90, "int4-row acc {:.4f}".format(i4["accuracy"])),
        ("memory-int4", i4["memory_bytes"] <= 0.30 * f["memory_bytes"],
         "int4 mem {} B vs fp32 {} B".format(i4["memory_bytes"], f["memory_bytes"])),
        ("failure-shown", g["accuracy"] <= 0.60, "int4-global acc {:.4f}".format(g["accuracy"])),
        ("fix-verified", i4["correct"] - g["correct"] >= 8,
         "int4-row {} correct vs global {} correct".format(i4["correct"], g["correct"])),
    ]
    ok = True
    for name, passed, detail in bars:
        print(("PASS " if passed else "FAIL ") + name + "  " + detail); ok = ok and passed
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
