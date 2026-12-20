"""Pass-condition harness for AIE 3.05: five bars, exit 0 only
when all pass. Grades a candidate coordination module (the
candidate must expose run_lab, run_baseline, run_coordinated,
QUESTIONS, SOURCES and effective_independent_minds, as the
solution module does):
  1. multi-beats-baseline-on-multisource -- the coordinated
     system fully grounds more multi-source questions than the
     single-retriever baseline, and grounds all of them;
  2. single-source-parity -- on single-source questions the
     coordinated system matches the baseline exactly (the second
     agent buys nothing there, and must lose nothing either);
  3. coordination-overhead-measured -- the coordination tax is
     counted, not asserted: more calls and more tokens than the
     baseline, and the effective-independent-minds arithmetic
     checks (two agents at rho 0.5 are worth 4/3 minds; ten
     thousand are worth about two);
  4. shared-state-contract-clean -- zero contract violations in
     the coordinated run;
  5. coordination-evidence-deterministic -- two full lab runs
     agree exactly.
"""
import argparse, importlib.util, os, sys


def load(path):
    spec = importlib.util.spec_from_file_location("cand305", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--candidate", default=None)
    a = ap.parse_args()
    path = a.candidate or os.path.join(os.path.dirname(__file__),
                                       "candidate.py")
    m = load(path)
    lab = m.run_lab()
    bars = []
    bars.append(("multi-beats-baseline-on-multisource",
                 lab["multi_multi_pass"] == lab["multi_questions"]
                 and lab["multi_multi_pass"] > lab["baseline_multi_pass"]))
    bars.append(("single-source-parity",
                 lab["multi_single_pass"] == lab["baseline_single_pass"]
                 == lab["single_questions"]))
    bars.append(("coordination-overhead-measured",
                 lab["multi_calls"] > lab["baseline_calls"]
                 and lab["multi_tokens"] > lab["baseline_tokens"]
                 and lab["overhead_tokens"] == lab["multi_tokens"] - lab["baseline_tokens"]
                 and abs(m.effective_independent_minds(2, 0.5) - 4.0 / 3.0) < 1e-9
                 and abs(m.effective_independent_minds(10000, 0.5) - 1.9998) < 1e-3))
    bars.append(("shared-state-contract-clean",
                 lab["contract_violations"] == 0))
    bars.append(("coordination-evidence-deterministic",
                 m.run_lab() == lab))
    ok = True
    for name, passed in bars:
        print(("PASS " if passed else "FAIL ") + name)
        ok = ok and passed
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
