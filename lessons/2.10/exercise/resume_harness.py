"""AIE 2.10 resume-pack harness: five bars.

Usage:
  python3 resume_harness.py                      # found candidate
  python3 resume_harness.py --candidate PATH     # a candidate module
                                                 # exposing Orchestrator

A worker 'kill' is simulated by abandoning the orchestrator
object entirely and constructing a new one on the same store
directory: only durably stored state can be resumed from.

Bars:
  1 happy        -- a clean orchestrated run completes and
                    indexes the document as policy.
  2 kill-resume  -- the worker is killed after the extract
                    checkpoint; a new worker resumes the run
                    and completes it WITHOUT re-executing
                    ingest or extract (attempt counts stay 1).
  3 exactly-once -- the worker is killed during the index
                    write, leaving a partial entry; resume
                    completes the run with exactly one index
                    entry and one counted index write.
  4 duplicate    -- a completed run re-submitted after a
                    restart is answered DUPLICATE and writes
                    nothing (total counted writes stay 1).
  5 schedule     -- a run due at tick 5 has not started at
                    tick 3 (status SCHEDULED, index empty)
                    and completes once tick 5 arrives.
Exit 0 iff all five bars pass.
"""

import importlib.util
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "solution"))


def load(path):
    spec = importlib.util.spec_from_file_location("cand210", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.Orchestrator


def killed(fn):
    try:
        fn()
    except Exception as exc:
        return type(exc).__name__ == "WorkerKilled"
    return False


def main():
    path = os.path.join(HERE, "candidate.py")
    if "--candidate" in sys.argv:
        path = sys.argv[sys.argv.index("--candidate") + 1]
    Orchestrator = load(path)
    bars = []

    d = tempfile.mkdtemp()
    o = Orchestrator(d)
    o.submit("d1", "run-happy")
    o.work()
    rec = o.run_record("run-happy")
    ok = rec["status"] == "COMPLETED" and o.index.get("d1", {}).get("category") == "policy"
    bars.append(("happy", ok, "status=%s category=%s" % (rec["status"], o.index.get("d1", {}).get("category"))))

    d = tempfile.mkdtemp()
    o = Orchestrator(d)
    o.submit("d1", "run-kill")
    killed(lambda: o.work(faults={"kill_after": "extract"}))
    o2 = Orchestrator(d)
    o2.work()
    rec = o2.run_record("run-kill")
    att = rec.get("attempts", {})
    ok = rec["status"] == "COMPLETED" and att.get("ingest") == 1 and att.get("extract") == 1
    bars.append(("kill-resume", ok, "status=%s ingest attempts=%s extract attempts=%s" % (rec["status"], att.get("ingest"), att.get("extract"))))

    d = tempfile.mkdtemp()
    o = Orchestrator(d)
    o.submit("d1", "run-partial")
    killed(lambda: o.work(faults={"kill_during_index": True}))
    o2 = Orchestrator(d)
    o2.work()
    rec = o2.run_record("run-partial")
    ok = rec["status"] == "COMPLETED" and len(o2.index) == 1 and o2.index_writes == 1 \
        and not o2.index.get("d1", {}).get("partial")
    bars.append(("exactly-once", ok, "status=%s entries=%d writes=%d" % (rec["status"], len(o2.index), o2.index_writes)))

    d = tempfile.mkdtemp()
    o = Orchestrator(d)
    o.submit("d1", "run-dup")
    o.work()
    o2 = Orchestrator(d)
    dup = o2.submit("d1", "run-dup")
    o2.work()
    total_writes = o2.index_writes if dup["status"] == "DUPLICATE" else o.index_writes + o2.index_writes
    ok = dup["status"] == "DUPLICATE" and total_writes == 1 and len(o2.index) == 1
    bars.append(("duplicate", ok, "resubmit=%s total writes=%d entries=%d" % (dup["status"], total_writes, len(o2.index))))

    d = tempfile.mkdtemp()
    o = Orchestrator(d)
    o.submit("d1", "run-sched", due_tick=5)
    o.advance(3)
    early_status = o.run_record("run-sched")["status"]
    early_ok = early_status == "SCHEDULED" and len(o.index) == 0
    o.advance(2)
    final_status = o.run_record("run-sched")["status"]
    ok = early_ok and final_status == "COMPLETED"
    bars.append(("schedule", ok, "at tick 3 status=%s, at tick 5 status=%s" % (early_status, final_status)))

    passed = 0
    for name, ok, detail in bars:
        print(("PASS " if ok else "FAIL ") + name + " -- " + detail)
        passed += 1 if ok else 0
    print("OVERALL: %s (%d/5 bars)" % ("PASS" if passed == 5 else "FAIL", passed))
    return 0 if passed == 5 else 1


if __name__ == "__main__":
    sys.exit(main())
