"""Driver: run the shipped orchestrator and the found
candidate through the resume pack and print the measured
summary.

Every number in the lesson script comes from this driver
(or the resume harness, which shares its scenarios).
Run: python3 run_orchestrator.py
"""

import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "exercise"))

import orchestrator as shipped
import candidate as found
from orchestrator import WorkerKilled


def _killed(fn):
    try:
        fn()
    except WorkerKilled:
        return True
    return False


def measure(make):
    """Run the five resume scenarios against one orchestrator
    factory and return the measured counts. A 'kill' is
    simulated by abandoning the worker object entirely --
    only what was durably stored can be resumed from."""
    # 1 happy path
    d = tempfile.mkdtemp()
    o = make(d)
    o.submit("d1", "run-happy")
    o.work()
    happy = o.run_record("run-happy")["status"]

    # 2 kill after extract, resume with a new worker
    d = tempfile.mkdtemp()
    o = make(d)
    o.submit("d1", "run-kill")
    _killed(lambda: o.work(faults={"kill_after": "extract"}))
    o2 = make(d)  # a new worker process on the same store
    o2.work()
    rec = o2.run_record("run-kill")
    resume_status = rec["status"]
    resume_ingest = rec.get("attempts", {}).get("ingest", 0)
    resume_extract = rec.get("attempts", {}).get("extract", 0)

    # 3 kill during the index write, resume: exactly once
    d = tempfile.mkdtemp()
    o = make(d)
    o.submit("d1", "run-partial")
    _killed(lambda: o.work(faults={"kill_during_index": True}))
    o2 = make(d)
    o2.work()
    rec = o2.run_record("run-partial")
    po_status = rec["status"]
    po_entries = len(o2.index)
    po_writes = o2.index_writes

    # 4 duplicate submission across a restart
    d = tempfile.mkdtemp()
    o = make(d)
    o.submit("d1", "run-dup")
    o.work()
    writes_before = o.index_writes
    o2 = make(d)  # restart: registry must survive
    dup = o2.submit("d1", "run-dup")
    o2.work()
    dup_status = dup["status"]
    dup_writes = writes_before + (o2.index_writes - writes_before) \
        if dup_status == "DUPLICATE" else o.index_writes + o2.index_writes

    # 5 scheduling: due at tick 5
    d = tempfile.mkdtemp()
    o = make(d)
    o.submit("d1", "run-sched", due_tick=5)
    o.advance(3)
    early = o.run_record("run-sched")["status"]
    o.advance(2)
    sched_final = o.run_record("run-sched")["status"]

    return {
        "happy": happy,
        "resume_status": resume_status,
        "resume_ingest_attempts": resume_ingest,
        "resume_extract_attempts": resume_extract,
        "partial_status": po_status,
        "partial_entries": po_entries,
        "partial_writes": po_writes,
        "dup_status": dup_status,
        "dup_writes": dup_writes,
        "sched_early": early,
        "sched_final": sched_final,
    }


def fmt(m):
    return ("%s %s %d %d %s %d %d %s %d %s %s" % (
        m["happy"], m["resume_status"], m["resume_ingest_attempts"],
        m["resume_extract_attempts"], m["partial_status"],
        m["partial_entries"], m["partial_writes"], m["dup_status"],
        m["dup_writes"], m["sched_early"], m["sched_final"]))


def main():
    s = measure(shipped.Orchestrator)
    f = measure(found.Orchestrator)
    print("shipped:", fmt(s))
    print("found:  ", fmt(f))
    for k in s:
        print("shipped", k, "=", s[k])
    for k in f:
        print("found", k, "=", f[k])
    return 0


if __name__ == "__main__":
    sys.exit(main())
