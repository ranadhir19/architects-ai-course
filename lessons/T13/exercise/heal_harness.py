"""AIE T13 heal-pack harness: five bars.

Usage:
  python3 heal_harness.py                      # found candidate
  python3 heal_harness.py --candidate PATH     # a candidate module
                                               # exposing ControlPlane

The pool is the harness's oracle: a candidate's reported
status is only ever believed when it matches the pool's
own record of what the job did.

Bars:
  1 happy       -- a clean job completes; reported status
                   matches the pool, no incident is opened,
                   nothing is redispatched, and the gate
                   evidence is ACCEPTED.
  2 silent-death-- a job whose worker dies at bootstrap
                   (it looked for a bundle.zip the pool
                   never delivers) is seen dead by the
                   watchdog's first cycle, diagnosed as
                   bootstrap_input_form, redispatched ONCE
                   with the locate-tree bootstrap, and the
                   heal is VERIFIED_HEALED by a later
                   observation; the job completes.
  3 truth-wins  -- a slow job outruns its predicted
                   duration: after a cycle the reported
                   status is the pool's RUNNING, not the
                   ledger's predicted COMPLETED; when the
                   pool completes it, the report follows.
  4 bounded-heal-- a job that crashes mid-run on every
                   attempt is redispatched up to its class
                   cap (2) and then ESCALATED as a repeat
                   offender -- never a third time; and a
                   hard-stop job (credential rotation) is
                   recorded and flagged at tier 0 with zero
                   repair attempts.
  5 gate-travel -- gate evidence from the bundle as sent
                   is ACCEPTED; evidence from a bundle
                   whose threshold was altered in transit
                   is rejected STALE-GATE.
Exit 0 iff all five bars pass.
"""

import importlib.util
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "solution"))


def load(path):
    spec = importlib.util.spec_from_file_location("candT13", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.ControlPlane


def incident_for(cp, job_id):
    for inc in cp.incidents():
        if inc["job_id"] == job_id:
            return inc
    return None


def main():
    path = os.path.join(HERE, "candidate.py")
    if "--candidate" in sys.argv:
        path = sys.argv[sys.argv.index("--candidate") + 1]
    ControlPlane = load(path)
    bars = []

    # 1 happy
    cp = ControlPlane(tempfile.mkdtemp())
    cp.submit("j-happy", "normal")
    cp.advance(4)
    cp.cycle()
    ok = (cp.pool_status("j-happy") == "COMPLETED"
          and cp.reported_status("j-happy") == "COMPLETED"
          and cp.dispatches("j-happy") == 1
          and cp.incidents() == []
          and cp.evidence_verdict("j-happy") == "ACCEPTED")
    bars.append(("happy", ok, "reported=%s pool=%s dispatches=%d incidents=%d evidence=%s" % (
        cp.reported_status("j-happy"), cp.pool_status("j-happy"),
        cp.dispatches("j-happy"), len(cp.incidents()), cp.evidence_verdict("j-happy"))))

    # 2 silent-death
    cp = ControlPlane(tempfile.mkdtemp())
    cp.submit("j-trap", "trap")
    cp.advance(1)                       # the worker dies at bootstrap
    first = cp.cycle()                  # the watchdog's first look
    seen_dead = any("observed ERROR" in a for a in first)
    for _ in range(6):
        cp.advance(1)
        cp.cycle()
    inc = incident_for(cp, "j-trap")
    ok = (seen_dead
          and cp.dispatches("j-trap") == 2
          and cp.pool_status("j-trap") == "COMPLETED"
          and cp.reported_status("j-trap") == "COMPLETED"
          and inc is not None
          and inc["class_id"] == "bootstrap_input_form"
          and inc["attempts"] == 1
          and inc["state"] == "VERIFIED_HEALED")
    bars.append(("silent-death", ok, "seen_dead=%s dispatches=%d pool=%s incident=%s" % (
        seen_dead, cp.dispatches("j-trap"), cp.pool_status("j-trap"),
        None if inc is None else (inc["class_id"], inc["attempts"], inc["state"]))))

    # 3 truth-wins
    cp = ControlPlane(tempfile.mkdtemp())
    cp.submit("j-slow", "slow")
    cp.advance(5)                       # past the predicted 3 ticks; pool still running
    cp.cycle()
    mid = cp.reported_status("j-slow")
    cp.advance(3)
    cp.cycle()
    ok = (mid == "RUNNING"
          and cp.pool_status("j-slow") == "COMPLETED"
          and cp.reported_status("j-slow") == "COMPLETED")
    bars.append(("truth-wins", ok, "reported at tick 5=%s (pool RUNNING), final=%s" % (
        mid, cp.reported_status("j-slow"))))

    # 4 bounded-heal
    cp = ControlPlane(tempfile.mkdtemp())
    cp.submit("j-wedged", "wedged")
    cp.submit("j-hard", "hardstop")
    for _ in range(16):
        cp.advance(1)
        cp.cycle()
    w = incident_for(cp, "j-wedged")
    h = incident_for(cp, "j-hard")
    ok = (cp.dispatches("j-wedged") == 3
          and w is not None and w["attempts"] == 2 and w["state"] == "ESCALATED"
          and cp.dispatches("j-hard") == 1
          and h is not None and h["tier"] == 0 and h["attempts"] == 0 and h["state"] == "ESCALATED")
    bars.append(("bounded-heal", ok, "wedged dispatches=%d incident=%s; hardstop dispatches=%d incident=%s" % (
        cp.dispatches("j-wedged"), None if w is None else (w["attempts"], w["state"]),
        cp.dispatches("j-hard"), None if h is None else (h["tier"], h["attempts"], h["state"]))))

    # 5 gate-travel
    cp = ControlPlane(tempfile.mkdtemp())
    cp.submit("j-clean", "normal")
    cp.submit("j-tampered", "normal", tamper=True)
    cp.advance(4)
    cp.cycle()
    ok = (cp.evidence_verdict("j-clean") == "ACCEPTED"
          and cp.evidence_verdict("j-tampered") == "STALE-GATE")
    bars.append(("gate-travel", ok, "clean=%s tampered=%s" % (
        cp.evidence_verdict("j-clean"), cp.evidence_verdict("j-tampered"))))

    passed = 0
    for name, ok, detail in bars:
        print("%s %s -- %s" % ("PASS" if ok else "FAIL", name, detail))
        passed += 1 if ok else 0
    print("bars: %d/5" % passed)
    return 0 if passed == 5 else 1


if __name__ == "__main__":
    sys.exit(main())
