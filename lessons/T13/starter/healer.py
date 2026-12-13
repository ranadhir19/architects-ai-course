"""AIE T13 starter: the pool and the dispatcher's ledger
are built; the supervision loop is yours to write.

What runs today: jobs dispatch to the pool, the pool runs
them (and kills them, in the scenario kinds), and the
control plane reports status from its own ledger -- the
dispatcher's intentions, never the pool's observations.
Run the heal harness against a ControlPlane with this
shape and you will reproduce the lesson's failure exactly:
the happy path passes and the other four bars fail,
because nothing here ever looks at the pool.

Your work, in the order the lesson builds it:
  1. a watchdog: on each cycle, poll the pool for every
     job and correct the ledger from what you observe;
  2. a taxonomy: match each observed failure's log
     signature to a declared class before acting;
  3. bounded healing: one proven repair per class, a
     lifetime attempt cap, escalation past the cap, and
     no repair at all for tier-0 (hard-stop) classes;
  4. verification by re-observation: a repair is a heal
     only when a later cycle sees the job healthy;
  5. travelling gates: accept gate evidence only when
     the hash of the bundle the worker received equals
     the hash of the bundle you sent.
"""

import hashlib
import json
import os

EXPECTED_TICKS = 3
STALE_AFTER = {"normal": 6, "slow": 12, "trap": 6, "wedged": 6, "hardstop": 6}
DURATIONS = {"normal": 3, "slow": 6, "trap": 3, "wedged": 99, "hardstop": 1}

# TODO 2: declare the taxonomy. Each class needs at
# least: class_id, the log signature that detects it,
# its tier (0 = record and flag only, 1 = bounded local
# repair), the repair's name, and its lifetime attempt
# cap. The lesson's three classes: bootstrap_input_form,
# worker_crash_midrun, credential_rotation_required.
TAXONOMY = []


def bundle_for(job_id):
    return {
        "job_id": job_id,
        "version": 1,
        "checks": {"min_words": 100, "max_peak_db": -1.0},
    }


def bundle_hash(bundle):
    canon = json.dumps(bundle, sort_keys=True).encode("utf-8")
    return hashlib.sha256(canon).hexdigest()


class Pool:
    """The worker pool: ground truth. Complete -- the
    lesson's failures are supervision failures, not pool
    failures."""

    def __init__(self):
        self.tick = 0
        self.jobs = {}

    def dispatch(self, job_id, kind, bootstrap="zip", bundle=None, tamper=False):
        received = json.loads(json.dumps(bundle)) if bundle else None
        if tamper and received is not None:
            received["checks"]["max_peak_db"] = -0.1
        job = self.jobs.setdefault(job_id, {"dispatches": 0})
        job.update({
            "kind": kind,
            "state": "BOOT",
            "age": 0,
            "bootstrap": bootstrap,
            "bundle": received,
            "log": "",
            "evidence": None,
        })
        job["dispatches"] += 1
        return job

    def advance(self, ticks=1):
        for _ in range(ticks):
            self.tick += 1
            for job in self.jobs.values():
                self._step(job)

    def _step(self, job):
        if job["state"] in ("COMPLETED", "ERROR"):
            return
        job["age"] += 1
        kind = job["kind"]
        if job["state"] == "BOOT":
            if kind == "trap" and job["bootstrap"] == "zip":
                job["state"] = "ERROR"
                job["log"] = "bootstrap: bundle.zip not found in delivered inputs"
                return
            if kind == "hardstop":
                job["state"] = "ERROR"
                job["log"] = "credential expired: rotation required before start"
                return
            job["state"] = "RUNNING"
            return
        if kind == "wedged" and job["age"] >= 3:
            job["state"] = "ERROR"
            job["log"] = "worker heartbeat lost mid-run"
            return
        if job["age"] - 1 >= DURATIONS[kind]:
            job["state"] = "COMPLETED"
            job["evidence"] = self._run_gates(job)

    def _run_gates(self, job):
        bundle = job["bundle"]
        outputs = {"words": 250, "peak_db": -1.8}
        verdicts = {
            "min_words": outputs["words"] >= bundle["checks"]["min_words"],
            "max_peak_db": outputs["peak_db"] <= bundle["checks"]["max_peak_db"],
        }
        return {"bundle_hash": bundle_hash(bundle), "outputs": outputs, "verdicts": verdicts}

    def status(self, job_id):
        return self.jobs[job_id]["state"]

    def log(self, job_id):
        return self.jobs[job_id]["log"]

    def dispatches(self, job_id):
        return self.jobs[job_id]["dispatches"]

    def evidence(self, job_id):
        return self.jobs[job_id]["evidence"]


class ControlPlane:
    def __init__(self, store_dir):
        self.store_dir = store_dir
        os.makedirs(store_dir, exist_ok=True)
        self.pool = Pool()
        self.ledger = {}
        self.incident_log = []
        self._incidents = {}

    def submit(self, job_id, kind="normal", tamper=False):
        bundle = bundle_for(job_id)
        self.pool.dispatch(job_id, kind, bootstrap="zip", bundle=bundle, tamper=tamper)
        self.ledger[job_id] = {
            "kind": kind,
            "status": "RUNNING",
            "bundle_hash": bundle_hash(bundle),
            "last_change": self.pool.tick,
            "stale": False,
        }

    def advance(self, ticks=1):
        self.pool.advance(ticks)

    def cycle(self):
        # TODO 1, 3, 4: observe the pool and correct the
        # ledger (truth wins); diagnose each observed
        # failure against TAXONOMY; apply bounded repairs;
        # close incidents only on a later healthy
        # observation. Return the list of actions taken.
        raise NotImplementedError(
            "cycle: poll the pool, correct the ledger, diagnose, heal within bounds"
        )

    def reported_status(self, job_id):
        # TODO 1: report the watchdog-corrected status,
        # including STALE for a job unchanged past its
        # class threshold -- never the raw ledger claim.
        raise NotImplementedError("reported_status: the corrected, observed status")

    def pool_status(self, job_id):
        return self.pool.status(job_id)

    def dispatches(self, job_id):
        return self.pool.dispatches(job_id)

    def incidents(self):
        return [
            {k: inc[k] for k in ("job_id", "class_id", "tier", "attempts", "state")}
            for inc in self.incident_log
        ]

    def evidence_verdict(self, job_id):
        # TODO 5: compare the evidence's bundle hash with
        # the hash recorded at dispatch; a mismatch is
        # STALE-GATE, whatever the verdicts say.
        raise NotImplementedError("evidence_verdict: hash the bundle the worker received")
