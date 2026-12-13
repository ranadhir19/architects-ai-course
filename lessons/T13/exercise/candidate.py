"""AIE T13 found candidate: a dispatcher that monitors
itself.

This is the control plane as found in the wild. It
dispatches jobs to the pool, writes RUNNING into its
ledger at dispatch time, and marks each job COMPLETED
when the job's *predicted* duration elapses. Its
monitoring cycle reads its own ledger -- never the pool --
so its picture of the world is exactly what it intended
to happen. It keeps no taxonomy, attempts no repair, and
accepts gate evidence on the worker's say-so, checking
the verdicts against its own pristine copy of the checks
rather than the copy the worker actually received.

It passes the happy path. Everything else in the heal
pack is invisible to it: a job that dies at bootstrap is
RUNNING in its ledger for as long as anyone cares to
look, a slow job is COMPLETED while it is still running,
a wedged job is never redispatched, and evidence from a
tampered gate bundle is accepted without a murmur.
"""

import hashlib
import json

EXPECTED_TICKS = 3
DURATIONS = {"normal": 3, "slow": 6, "trap": 3, "wedged": 99, "hardstop": 1}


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
    """The worker pool: ground truth. Identical physics to
    the shipped system -- the candidate's flaw is not in
    its pool, it is in what it refuses to look at."""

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
    """Dispatcher + self-monitoring. The store_dir argument
    is accepted and ignored: nothing here is durable, and
    nothing here is observed."""

    def __init__(self, store_dir):
        self.pool = Pool()
        self.ledger = {}

    def submit(self, job_id, kind="normal", tamper=False):
        bundle = bundle_for(job_id)
        self.pool.dispatch(job_id, kind, bootstrap="zip", bundle=bundle, tamper=tamper)
        self.ledger[job_id] = {
            "kind": kind,
            "status": "RUNNING",
            "submitted_tick": self.pool.tick,
            "bundle_hash": bundle_hash(bundle),
        }

    def advance(self, ticks=1):
        self.pool.advance(ticks)
        # The prediction engine: a job is COMPLETED once its
        # predicted duration has elapsed, whatever the pool
        # says -- the pool is never asked.
        for rec in self.ledger.values():
            if rec["status"] == "RUNNING" and self.pool.tick - rec["submitted_tick"] >= EXPECTED_TICKS:
                rec["status"] = "COMPLETED"

    def cycle(self):
        """The monitoring cycle: re-read the ledger, find it
        exactly as written, and take no action. Returns the
        actions taken -- always none."""
        return []

    def reported_status(self, job_id):
        return self.ledger[job_id]["status"]

    def pool_status(self, job_id):
        return self.pool.status(job_id)

    def dispatches(self, job_id):
        return self.pool.dispatches(job_id)

    def incidents(self):
        return []

    def evidence_verdict(self, job_id):
        ev = self.pool.evidence(job_id)
        if ev is None:
            return "NONE"
        # Verdicts checked against the dispatcher's own
        # pristine copy of the checks. The hash of the
        # bundle the worker actually received is never
        # compared -- a tampered bundle's evidence sails
        # through, because its verdicts were computed
        # against the tampered thresholds and pass them.
        return "ACCEPTED" if all(ev["verdicts"].values()) else "GATE-FAIL"
