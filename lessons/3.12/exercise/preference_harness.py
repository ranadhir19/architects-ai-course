"""Exercise harness for AIE 3.12 -- DPO & RLHF.

Usage: python3 preference_harness.py [--candidate PATH]

The candidate module must expose evaluate() returning a dict with keys
base, rm, dpo-low, dpo, rlhf-peak, rlhf-late, mitigated, each a dict with
"accuracy" (held-out TRUE preference accuracy), plus "mean_length" and
"proxy_reward" on the rlhf/mitigated rows. Five bars, all must pass:

  rm-learns        reward model beats the base policy by 10+ points
  dpo-gain         tuned DPO beats the base policy by 10+ points
  beta-window      tuned beta beats the weak-anchor beta by 2+ points
  overopt-shown    late RLHF is worse than peak RLHF on TRUE accuracy
                   while its chosen responses are longer (the hack, shown)
  mitigation-works the length-penalised run beats late RLHF by 10+
                   points and chooses shorter responses than late RLHF
"""
import argparse
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def load_candidate(path):
    spec = importlib.util.spec_from_file_location("candidate", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--candidate", default=os.path.join(HERE, "candidate.py"))
    args = ap.parse_args()
    cand = load_candidate(args.candidate)
    m = cand.evaluate()
    bars = []

    def bar(name, ok, detail):
        bars.append(ok)
        print("{} {} -- {}".format("PASS" if ok else "FAIL", name, detail))

    base = m["base"]["accuracy"]
    bar("rm-learns", m["rm"]["accuracy"] >= base + 0.10,
        "rm {:.4f} vs base {:.4f}".format(m["rm"]["accuracy"], base))
    bar("dpo-gain", m["dpo"]["accuracy"] >= base + 0.10,
        "dpo {:.4f} vs base {:.4f}".format(m["dpo"]["accuracy"], base))
    bar("beta-window", m["dpo"]["accuracy"] >= m["dpo-low"]["accuracy"] + 0.02,
        "dpo {:.4f} vs dpo-low {:.4f}".format(
            m["dpo"]["accuracy"], m["dpo-low"]["accuracy"]))
    bar("overopt-shown",
        m["rlhf-late"]["accuracy"] <= m["rlhf-peak"]["accuracy"] - 0.02
        and m["rlhf-late"]["mean_length"] > m["rlhf-peak"]["mean_length"],
        "peak {:.4f} len {:.3f} -> late {:.4f} len {:.3f}".format(
            m["rlhf-peak"]["accuracy"], m["rlhf-peak"]["mean_length"],
            m["rlhf-late"]["accuracy"], m["rlhf-late"]["mean_length"]))
    bar("mitigation-works",
        m["mitigated"]["accuracy"] >= m["rlhf-late"]["accuracy"] + 0.10
        and m["mitigated"]["mean_length"] < m["rlhf-late"]["mean_length"],
        "mitigated {:.4f} len {:.3f} vs late {:.4f} len {:.3f}".format(
            m["mitigated"]["accuracy"], m["mitigated"]["mean_length"],
            m["rlhf-late"]["accuracy"], m["rlhf-late"]["mean_length"]))
    print("OVERALL", "PASS" if all(bars) else "FAIL",
          "({}/5)".format(sum(bars)))
    sys.exit(0 if all(bars) else 1)


if __name__ == "__main__":
    main()
