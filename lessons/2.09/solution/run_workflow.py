"""Driver: run the shipped workflow and the found candidate
through the chaos pack and print the measured summary.

Every number in the lesson script comes from this driver
(or the chaos harness, which shares its scenarios).
Run: python3 run_workflow.py
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "exercise"))

import workflow as shipped
import candidate as found


def measure(make):
    """Run the five chaos scenarios against one workflow
    factory and return the measured counts."""
    # 1 happy path
    wf = make()
    happy = wf.run("d1", "run-happy")
    # 2 timeouts: extract times out twice, then succeeds
    wf2 = make()
    tmo = wf2.run("d1", "run-timeout", faults={"extract": ["timeout", "timeout"]})
    # 3 bad outputs: extract returns malformed output twice
    wf3 = make()
    bad = wf3.run("d1", "run-bad", faults={"extract": ["bad_output", "bad_output"]})
    # 4 partial failure: index crashes after a partial write
    #    on every attempt
    wf4 = make()
    part = wf4.run("d1", "run-partial",
                   faults={"index": ["crash_after_write"] * 5})
    orphans = wf4.orphans("d1")
    # 5 idempotency: the same run submitted twice
    wf5 = make()
    wf5.run("d1", "run-dup")
    dup = wf5.run("d1", "run-dup")
    return {
        "happy": happy["status"],
        "timeout_status": tmo["status"],
        "timeout_attempts": tmo["attempts"].get("extract", 0),
        "bad_status": bad["status"],
        "bad_attempts": bad["attempts"].get("extract", 0),
        "bad_category": (bad.get("result") or {}).get("category"),
        "partial_status": part["status"],
        "orphans": orphans,
        "dup_status": dup["status"],
        "index_entries": len(wf5.index),
        "index_writes": wf5.index_writes,
    }


def fmt(m):
    return ("%s %s %d %s %d %s %s %d %s %d %d" % (
        m["happy"], m["timeout_status"], m["timeout_attempts"],
        m["bad_status"], m["bad_attempts"], m["bad_category"],
        m["partial_status"], m["orphans"], m["dup_status"],
        m["index_entries"], m["index_writes"]))


def main():
    s = measure(shipped.Workflow)
    f = measure(found.Workflow)
    print("shipped:", fmt(s))
    print("found:  ", fmt(f))
    for k in s:
        print("shipped", k, "=", s[k])
    for k in f:
        print("found", k, "=", f[k])
    return 0


if __name__ == "__main__":
    sys.exit(main())
