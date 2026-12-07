"""Capstone exercise harness.

    python3 acceptance_harness.py [--candidate candidate.py]

Reports each of the five standards PASS or FAIL for the
candidate configuration and exits 0 only if all five pass.
The exercise solution is the default target.
"""

import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOL = os.path.join(HERE, "..", "solution")
sys.path.insert(0, SOL)


def load_candidate(path):
    spec = importlib.util.spec_from_file_location("candidate_mod", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.CANDIDATE


def main():
    target = os.path.join(HERE, "solution", "candidate.py")
    if "--candidate" in sys.argv:
        target = sys.argv[sys.argv.index("--candidate") + 1]
    import capstone
    r = capstone.run_acceptance(load_candidate(target))
    ok = True
    for name, passed in r["checks"].items():
        print("{} {}".format("PASS" if passed else "FAIL", name))
        ok = ok and passed
    print("VERDICT: " + ("all five standards met" if ok else "standards missed -- see above"))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
