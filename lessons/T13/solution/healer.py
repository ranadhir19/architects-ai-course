"""AIE T13 shipped system: a dispatcher, a worker pool, a
watchdog, and a local healer.

The lesson in one paragraph. A dispatcher sends jobs to a
worker pool and writes what it *intends* into its ledger.
Intentions are not observations: a job can die two seconds
after dispatch while the ledger goes on saying RUNNING, and
a job can be marked COMPLETED by prediction while it is
still running. This module builds the supervision loop that
closes the gap:

  - the POOL is the ground truth. Only the pool knows what
    a job is actually doing.
  - the WATCHDOG polls the pool on a cycle and corrects the
    ledger from what it observes. A job is never reported
    RUNNING (or COMPLETED) on ledger state alone.
  - the HEALER matches each observed failure against a
    declared taxonomy of failure classes. Each class names
    its signature, its tier, its one proven repair, its
    lifetime attempt cap, and the re-observation that
    verifies the heal. Anything novel, anything in a
    hard-stop class, and anything that exhausts its cap is
    escalated -- recorded, with evidence -- never improvised
    on.
  - the GATES TRAVEL with the job. The checks and thresholds
    a worker must run are bundled at dispatch and hashed;
    the worker returns evidence stamped with the hash of
    the bundle it actually received, and the collector
    accepts the evidence only if that hash is the hash that
    was sent. A tampered or stale bundle's evidence is
    rejected as STALE-GATE.

Everything is simulated in ticks, in-process, with the
standard library only: the pool is a deterministic state
machine, so every number in the lesson reproduces exactly.

Job kinds (the scenario pack):
  normal   -- runs 3 ticks, completes, gates pass.
  slow     -- runs 6 ticks; the dispatcher predicted 3.
  trap     -- the pool delivers its inputs as an extracted
              file tree; a worker bootstrapping for a
              "bundle.zip" dies at tick 1. Redispatched
              with the locate-tree bootstrap it runs.
  wedged   -- the worker's heartbeat is lost mid-run on
              every attempt.
  hardstop -- fails at tick 1 with a credential-expired
              signature; the only fix is a credential
              rotation, which no healer may perform.
"""

import hashlib
import json
import os

EXPECTED_TICKS = 3          # what the dispatcher predicts for every job
# Staleness is judged per job class: a job is STALE only
# when it shows no observed change for longer than its own
# class allows. A slow job running to tick 8 is healthy; a
# fast job unchanged at tick 7 is not.
STALE_AFTER = {"normal": 6, "slow": 12, "trap": 6, "wedged": 6, "hardstop": 6}
DURATIONS = {"normal": 3, "slow": 6, "trap": 3, "wedged": 99, "hardstop": 1}

# The failure taxonomy: the healer's knowledge pack, in
# miniature. Each entry is one class: how it is recognised,
# what tier of authority it carries, the one proven repair,
# the lifetime attempt cap, and how a heal is verified.
TAXONOMY = [
    {
        "class_id": "bootstrap_input_form",
        "signature": "bundle.zip not found",
        "tier": 1,
        "repair": "redispatch_locate_tree",
        "max_attempts": 1,
        "verify": "running_or_completed -- the failure was at bootstrap, so a job observed RUNNING is past the point of failure",
    },
    {
        "class_id": "worker_crash_midrun",
        "signature": "heartbeat lost",
        "tier": 1,
        "repair": "redispatch_same",
        "max_attempts": 2,
        "verify": "completed -- the failure was mid-run, so only a finished run proves the heal; passing the crash point once proves nothing",
    },
    {
        "class_id": "credential_rotation_required",
        "signature": "credential expired",
        "tier": 0,
        "repair": None,
        "max_attempts": 0,
        "verify": "none -- record and flag; a human rotates credentials",
    },
]


def bundle_for(job_id):
    """The gate bundle that travels with a job: the checks
    the worker must run on site, with their thresholds."""
    return {
        "job_id": job_id,
        "version": 1,
        "checks": {"min_words": 100, "max_peak_db": -1.0},
    }


def bundle_hash(bundle):
    canon = json.dumps(bundle, sort_keys=True).encode("utf-8")
    return hashlib.sha256(canon).hexdigest()


class Pool:
    """The worker pool: ground truth. A job's real state
    lives here and nowhere else."""

    def __init__(self):
        self.tick = 0
        self.jobs = {}

    def dispatch(self, job_id, kind, bootstrap="zip", bundle=None, tamper=False):
        received = json.loads(json.dumps(bundle)) if bundle else None
        if tamper and received is not None:
            # The copy that reached the worker is not the copy
            # that was sent: one threshold was altered in
            # transit. Its hash will not match on return.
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
        # RUNNING
        if kind == "wedged" and job["age"] >= 3:
            job["state"] = "ERROR"
            job["log"] = "worker heartbeat lost mid-run"
            return
        if job["age"] - 1 >= DURATIONS[kind]:
            job["state"] = "COMPLETED"
            job["evidence"] = self._run_gates(job)

    def _run_gates(self, job):
        """The worker runs the bundled gates on site and
        returns evidence stamped with the hash of the bundle
        it actually received."""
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
    """Dispatcher + watchdog + healer. The operator-facing
    status is the watchdog-corrected ledger: truth wins."""

    def __init__(self, store_dir):
        self.store_dir = store_dir
        os.makedirs(store_dir, exist_ok=True)
        self.pool = Pool()
        self.ledger = {}       # job_id -> dispatcher's record, corrected by observation
        self.incident_log = [] # every incident, in order
        self._incidents = {}   # job_id -> open/latest incident dict

    # -- dispatcher -------------------------------------------------
    def submit(self, job_id, kind="normal", tamper=False):
        bundle = bundle_for(job_id)
        self.pool.dispatch(job_id, kind, bootstrap="zip", bundle=bundle, tamper=tamper)
        self.ledger[job_id] = {
            "kind": kind,
            "status": "RUNNING",            # the dispatcher's claim at dispatch time
            "bundle_hash": bundle_hash(bundle),
            "last_change": self.pool.tick,
            "stale": False,
        }

    def advance(self, ticks=1):
        self.pool.advance(ticks)

    # -- the supervision cycle --------------------------------------
    def cycle(self):
        """One cycle: observe (watchdog) -> diagnose ->
        heal within bounds -> leave verification to the
        next observation. Returns the actions taken."""
        actions = []
        self._observe(actions)
        self._diagnose_and_heal(actions)
        self._save()
        return actions

    def _observe(self, actions):
        for job_id, rec in self.ledger.items():
            truth = self.pool.status(job_id)
            if truth != rec["status"]:
                actions.append("watchdog: %s ledger %s -> observed %s" % (job_id, rec["status"], truth))
                rec["status"] = truth
                rec["last_change"] = self.pool.tick
                rec["stale"] = False
            elif truth in ("BOOT", "RUNNING") and self.pool.tick - rec["last_change"] > STALE_AFTER[rec["kind"]]:
                if not rec["stale"]:
                    rec["stale"] = True
                    actions.append("watchdog: %s STALE (no observed change for %d ticks)" % (job_id, self.pool.tick - rec["last_change"]))
            # two-phase verification: a redispatched job seen
            # healthy on a LATER observation closes its
            # incident -- where "healthy" is the class's own
            # verify rule, not the repair's exit state
            inc = self._incidents.get(job_id)
            if inc and inc["state"] == "REPAIR_DISPATCHED":
                mode = inc["class"]["verify"].split(" --")[0]
                healed = truth == "COMPLETED" or (mode == "running_or_completed" and truth == "RUNNING")
                if healed:
                    inc["state"] = "VERIFIED_HEALED"
                    actions.append("healer: %s %s VERIFIED_HEALED by re-observation (%s)" % (job_id, inc["class_id"], truth))

    def _diagnose_and_heal(self, actions):
        for job_id, rec in self.ledger.items():
            if self.pool.status(job_id) != "ERROR":
                continue
            inc = self._incidents.get(job_id)
            if inc and inc["state"] in ("VERIFIED_HEALED", "ESCALATED"):
                continue
            if inc is None:
                inc = self._new_incident(job_id)
                self._incidents[job_id] = inc
                self.incident_log.append(inc)
            cls = inc["class"]
            if cls is None:
                inc["state"] = "ESCALATED"
                actions.append("healer: %s novel failure, no class matched -- ESCALATED" % job_id)
                continue
            if cls["tier"] == 0 or cls["repair"] is None:
                inc["state"] = "ESCALATED"
                actions.append("healer: %s %s is tier 0 (hard stop) -- recorded and flagged, no repair attempted" % (job_id, cls["class_id"]))
                continue
            if inc["attempts"] >= cls["max_attempts"]:
                inc["state"] = "ESCALATED"
                actions.append("healer: %s %s heal bound exhausted (%d attempts) -- ESCALATED as repeat offender" % (job_id, cls["class_id"], inc["attempts"]))
                continue
            # bounded Tier-1 repair: one attempt, this cycle
            mode = "locate_tree" if cls["repair"] == "redispatch_locate_tree" else "zip"
            bundle = bundle_for(job_id)
            self.pool.dispatch(job_id, rec["kind"], bootstrap=mode, bundle=bundle)
            rec["bundle_hash"] = bundle_hash(bundle)
            rec["status"] = "BOOT"
            rec["last_change"] = self.pool.tick
            rec["stale"] = False
            inc["attempts"] += 1
            inc["state"] = "REPAIR_DISPATCHED"
            actions.append("healer: %s %s repair %s dispatched (attempt %d of %d)" % (job_id, cls["class_id"], cls["repair"], inc["attempts"], cls["max_attempts"]))

    def _new_incident(self, job_id):
        log = self.pool.log(job_id)
        matched = None
        for cls in TAXONOMY:
            if cls["signature"] in log:
                matched = cls
                break
        return {
            "job_id": job_id,
            "class_id": matched["class_id"] if matched else "novel",
            "tier": matched["tier"] if matched else 0,
            "attempts": 0,
            "state": "OPEN",
            "evidence": log,
            "class": matched,
        }

    # -- operator-facing reads ---------------------------------------
    def reported_status(self, job_id):
        rec = self.ledger[job_id]
        if rec["stale"] and rec["status"] in ("BOOT", "RUNNING"):
            return "STALE"
        return rec["status"]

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
        ev = self.pool.evidence(job_id)
        if ev is None:
            return "NONE"
        if ev["bundle_hash"] != self.ledger[job_id]["bundle_hash"]:
            return "STALE-GATE"
        if not all(ev["verdicts"].values()):
            return "GATE-FAIL"
        return "ACCEPTED"

    # -- persistence --------------------------------------------------
    def _save(self):
        path = os.path.join(self.store_dir, "incidents.json")
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(self.incidents(), fh, indent=1, sort_keys=True)
