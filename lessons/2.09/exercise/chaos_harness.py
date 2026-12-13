"""AIE 2.09 chaos-pack harness: five bars.

Usage:
  python3 chaos_harness.py                      # found candidate
  python3 chaos_harness.py --candidate PATH     # a candidate module
                                                # exposing Workflow

Bars:
  1 happy        -- a clean run completes all three steps
                    and indexes the document as policy.
  2 timeout      -- extract times out twice; the run still
                    completes, on the third attempt.
  3 bad-output   -- extract returns malformed output twice;
                    the run completes with the correct
                    category, the garbage never indexed.
  4 partial      -- the index step crashes after a partial
                    write on every attempt; the run fails
                    COMPENSATED with zero orphans.
  5 idempotent   -- the same run_id submitted twice indexes
                    the document exactly once.
Exit 0 iff all five bars pass.
"""

import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def load(path):
    spec = importlib.util.spec_from_file_location("cand", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.Workflow


def main():
    path = os.path.join(HERE, "candidate.py")
    if "--candidate" in sys.argv:
        path = sys.argv[sys.argv.index("--candidate") + 1]
    Workflow = load(path)
    bars = []

    wf = Workflow()
    r = wf.run("d1", "run-happy")
    ok = r["status"] == "COMPLETED" and wf.index.get("d1", {}).get("category") == "policy"
    bars.append(("happy", ok, "status=%s category=%s" % (r["status"], wf.index.get("d1", {}).get("category"))))

    wf = Workflow()
    r = wf.run("d1", "run-timeout", faults={"extract": ["timeout", "timeout"]})
    ok = r["status"] == "COMPLETED" and r["attempts"].get("extract") == 3
    bars.append(("timeout", ok, "status=%s extract attempts=%s" % (r["status"], r["attempts"].get("extract"))))

    wf = Workflow()
    r = wf.run("d1", "run-bad", faults={"extract": ["bad_output", "bad_output"]})
    ok = r["status"] == "COMPLETED" and wf.index.get("d1", {}).get("category") == "policy"
    bars.append(("bad-output", ok, "status=%s indexed category=%s" % (r["status"], wf.index.get("d1", {}).get("category"))))

    wf = Workflow()
    r = wf.run("d1", "run-partial", faults={"index": ["crash_after_write"] * 5})
    ok = r["status"] == "FAILED_COMPENSATED" and wf.orphans("d1") == 0
    bars.append(("partial", ok, "status=%s orphans=%d" % (r["status"], wf.orphans("d1"))))

    wf = Workflow()
    wf.run("d1", "run-dup")
    r = wf.run("d1", "run-dup")
    ok = len(wf.index) == 1 and wf.index_writes == 1
    bars.append(("idempotent", ok, "index entries=%d index writes=%d second status=%s" % (len(wf.index), wf.index_writes, r["status"])))

    passed = 0
    for name, ok, detail in bars:
        print(("PASS " if ok else "FAIL ") + name + " -- " + detail)
        passed += 1 if ok else 0
    print("OVERALL: %s (%d/5 bars)" % ("PASS" if passed == 5 else "FAIL", passed))
    return 0 if passed == 5 else 1


if __name__ == "__main__":
    sys.exit(main())
