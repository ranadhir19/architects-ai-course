"""Driver: run the shipped control plane and the found
candidate through the heal pack and print the measured
summary.

Every number in the lesson script comes from this driver
(or the heal harness, which shares its scenarios).
Run: python3 run_healer.py
"""

import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "exercise"))

import healer as shipped
import candidate as found


def incident_for(cp, job_id):
    for inc in cp.incidents():
        if inc["job_id"] == job_id:
            return inc
    return None


def measure(ControlPlane):
    out = {}

    cp = ControlPlane(tempfile.mkdtemp())
    cp.submit("j-happy", "normal")
    cp.advance(4)
    cp.cycle()
    out["happy"] = cp.reported_status("j-happy")

    cp = ControlPlane(tempfile.mkdtemp())
    cp.submit("j-trap", "trap")
    cp.advance(1)
    cp.cycle()
    for _ in range(6):
        cp.advance(1)
        cp.cycle()
    inc = incident_for(cp, "j-trap")
    out["trap_dispatches"] = cp.dispatches("j-trap")
    out["trap_final"] = cp.reported_status("j-trap")
    out["trap_incident"] = "none" if inc is None else inc["state"]

    cp = ControlPlane(tempfile.mkdtemp())
    cp.submit("j-slow", "slow")
    cp.advance(5)
    cp.cycle()
    out["slow_mid"] = cp.reported_status("j-slow")
    cp.advance(3)
    cp.cycle()
    out["slow_final"] = cp.reported_status("j-slow")

    cp = ControlPlane(tempfile.mkdtemp())
    cp.submit("j-wedged", "wedged")
    cp.submit("j-hard", "hardstop")
    for _ in range(16):
        cp.advance(1)
        cp.cycle()
    w = incident_for(cp, "j-wedged")
    h = incident_for(cp, "j-hard")
    out["wedged_dispatches"] = cp.dispatches("j-wedged")
    out["wedged_incident"] = "none" if w is None else w["state"]
    out["hard_dispatches"] = cp.dispatches("j-hard")
    out["hard_attempts"] = "none" if h is None else h["attempts"]

    cp = ControlPlane(tempfile.mkdtemp())
    cp.submit("j-clean", "normal")
    cp.submit("j-tampered", "normal", tamper=True)
    cp.advance(4)
    cp.cycle()
    out["gate_clean"] = cp.evidence_verdict("j-clean")
    out["gate_tampered"] = cp.evidence_verdict("j-tampered")
    return out


def fmt(out):
    return "%s %s %s %s %s %s %s %s %s %s %s" % (
        out["happy"], out["trap_dispatches"], out["trap_final"], out["trap_incident"],
        out["slow_mid"], out["slow_final"],
        out["wedged_dispatches"], out["wedged_incident"],
        out["hard_dispatches"], out["hard_attempts"],
        out["gate_clean"] + "/" + out["gate_tampered"],
    )


if __name__ == "__main__":
    print(fmt(measure(shipped.ControlPlane)))
    print(fmt(measure(found.ControlPlane)))
