"""Exercise 2.01 harness — three bars, all measured, none quoted.

  retrieval   the candidate's top-1 answer is the expected
              document on all five probe questions
  word-order  the candidate's cosine for the reversed pair
              is 1.0 (within 0.001): it must REPORT the
              identical-vector failure, not hide it
  negation    the candidate's cosine for the negation pair
              lands in [0.50, 0.85] — high, because the words
              are shared; below 1, because the negation is a
              real coordinate (the shipped stack: 0.6767)

Usage: python3 embed_harness.py [--candidate PATH]
Exit 0 only when every bar is met.
"""

import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "solution"))
import corpus  # noqa: E402


def load(path):
    spec = importlib.util.spec_from_file_location("cand", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    path = os.path.join(HERE, "candidate.py")
    if "--candidate" in sys.argv:
        path = sys.argv[sys.argv.index("--candidate") + 1]
    cand = load(path)
    bars = []

    probes = cand.run_probes()
    want = {qid: w for qid, _, w in corpus.QUERIES}
    missed = [q for q in want if probes.get(q) != want[q]]
    bars.append(("retrieval", not missed,
                 "top-1 %d of %d, missed: %s"
                 % (len(want) - len(missed), len(want),
                    ", ".join(missed) or "none")))

    wo = cand.word_order_cosine()
    bars.append(("word-order", abs(wo - 1.0) <= 0.001,
                 "reversed-pair cosine %.4f (bar: 1.000 +/- 0.001)"
                 % wo))

    ng = cand.negation_cosine()
    bars.append(("negation", 0.50 <= ng <= 0.85,
                 "negation-pair cosine %.4f (bar: 0.50 to 0.85)"
                 % ng))

    ok = True
    for name, passed, detail in bars:
        print("%s %s — %s" % ("PASS" if passed else "FAIL",
                              name, detail))
        ok = ok and passed
    print("OVERALL:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
