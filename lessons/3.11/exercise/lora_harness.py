"""Pass-condition harness for the AIE 3.11 exercise.

Bars (all five, in one run, against the candidate's evaluate()):
  lora-gain          LoRA rank 8 beats the prompting baseline by at least
                     20 accuracy points on the held-out set
  rank-failure       LoRA rank 1 does NOT beat the prompting baseline --
                     the genuine failure must be shown, measured, not
                     asserted (the task's true update is rank 4)
  fix-verified       LoRA rank 4 beats rank 1 by at least 25 points and
                     beats the prompting baseline: raising the rank to
                     the rank the task needs fixes the failure
  param-efficiency   LoRA rank 4 trains fewer parameters than the full
                     matrix (120 of 144) and still scores at least 0.70
  qlora-parity       QLoRA rank 8 lands within 5 points of LoRA rank 8,
                     beats the prompting baseline, and stores the whole
                     model in fewer bytes than LoRA rank 8
Usage: python3 lora_harness.py [--candidate PATH]  (default: candidate.py
beside this file - the naive prompting-only build, which fails by design).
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
    prompt = r["prompting"]; l1 = r["lora-1"]; l4 = r["lora-4"]; l8 = r["lora-8"]; q8 = r["qlora-8"]
    bars = [
        ("lora-gain", l8["accuracy"] >= prompt["accuracy"] + 0.20,
         "lora-8 {:.4f} vs prompting {:.4f}".format(l8["accuracy"], prompt["accuracy"])),
        ("rank-failure", l1["accuracy"] <= prompt["accuracy"],
         "lora-1 {:.4f} vs prompting {:.4f} (rank 1 cannot beat the prompt)".format(
             l1["accuracy"], prompt["accuracy"])),
        ("fix-verified", l4["accuracy"] >= l1["accuracy"] + 0.25 and l4["accuracy"] > prompt["accuracy"],
         "lora-4 {:.4f} vs lora-1 {:.4f} and prompting {:.4f}".format(
             l4["accuracy"], l1["accuracy"], prompt["accuracy"])),
        ("param-efficiency", l4["trainable"] < r["total_params"] and l4["accuracy"] >= 0.70,
         "lora-4 trainable {} of {} full, acc {:.4f}".format(
             l4["trainable"], r["total_params"], l4["accuracy"])),
        ("qlora-parity", q8["accuracy"] >= l8["accuracy"] - 0.05 and q8["accuracy"] > prompt["accuracy"]
         and q8["memory_bytes"] < l8["memory_bytes"],
         "qlora-8 {:.4f} in {} B vs lora-8 {:.4f} in {} B".format(
             q8["accuracy"], q8["memory_bytes"], l8["accuracy"], l8["memory_bytes"])),
    ]
    ok = True
    for name, passed, detail in bars:
        print(("PASS " if passed else "FAIL ") + name + "  " + detail); ok = ok and passed
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
