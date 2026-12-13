"""AIE 2.10 shipped solution: the 2.09 document workflow on an
orchestrator with durable, resumable state.

2.09's workflow lived inside one process: if that process
died mid-run, the run died with it -- its steps, its attempt
counts and its place in the pipeline existed only in memory.
This lesson gives the workflow an orchestrator:

  - a durable state store: every run's record -- status,
    steps completed, attempt counts, staged artefacts --
    is written to disk after every step (a checkpoint), so
    the state survives the worker;
  - a run registry: every submitted run_id is recorded
    durably, so re-submitting a completed run -- even after
    a restart -- is a no-op, never a second execution;
  - a scheduler: a run carries a due tick; the orchestrator
    works only runs whose tick has arrived;
  - a resume protocol: a new worker on the same store loads
    the run's record and continues at the first step that
    has no checkpoint -- completed steps are never
    re-executed;
  - exactly-once completion: the index write is keyed by
    run_id and counted only when it commits, so a worker
    killed mid-write, resumed by another worker, still
    leaves exactly one index entry and one counted write.

The steps themselves are 2.09's, unchanged in substance:
ingest, extract (the model step, behind its output
contract), index -- with 2.09's retry policy inside each
step execution. What is new is everything around them:
scheduling, durability, and resume.
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "2.09", "solution"))

from workflow import DOCS, classify, valid_extraction, BadOutput  # noqa: E402

MAX_ATTEMPTS = 3
STEPS = ("ingest", "extract", "index")


class WorkerKilled(Exception):
    """The worker process died. Whatever was checkpointed
    before this moment is all the next worker will know."""


class StateStore:
    """A JSON-file state store with atomic replacement:
    a checkpoint is either fully on disk or not at all."""

    def __init__(self, directory):
        self.directory = directory
        os.makedirs(directory, exist_ok=True)
        self.path = os.path.join(directory, "state.json")

    def load(self):
        if not os.path.exists(self.path):
            return {"tick": 0, "runs": {}, "index": {}, "index_writes": 0}
        with open(self.path) as fh:
            return json.load(fh)

    def save(self, state):
        tmp = self.path + ".tmp"
        with open(tmp, "w") as fh:
            json.dump(state, fh, indent=1, sort_keys=True)
        os.replace(tmp, self.path)


class Orchestrator:
    """The shipped orchestrator: scheduling, durable
    checkpoints, resume, exactly-once completion."""

    def __init__(self, store_dir):
        self.store = StateStore(store_dir)
        self.state = self.store.load()

    # -- registry ------------------------------------------------
    def submit(self, doc_id, run_id, due_tick=0):
        if run_id in self.state["runs"]:
            return {"status": "DUPLICATE", "run_id": run_id}
        self.state["runs"][run_id] = {
            "doc_id": doc_id, "status": "SCHEDULED", "due_tick": due_tick,
            "steps_done": [], "attempts": {}, "staging": None,
            "extraction": None, "error": None,
        }
        self.store.save(self.state)
        return {"status": "SCHEDULED", "run_id": run_id}

    def run_record(self, run_id):
        rec = self.state["runs"].get(run_id)
        return rec if rec is not None else {"status": "LOST", "run_id": run_id}

    # -- scheduler -------------------------------------------------
    def advance(self, ticks=1, faults=None):
        self.state["tick"] += ticks
        self.store.save(self.state)
        return self.work(faults=faults)

    def work(self, faults=None):
        faults = faults or {}
        worked = []
        for run_id in sorted(self.state["runs"]):
            rec = self.state["runs"][run_id]
            if rec["status"] in ("COMPLETED", "FAILED_COMPENSATED"):
                continue
            if rec["due_tick"] > self.state["tick"]:
                continue
            self._execute(run_id, faults)
            worked.append(run_id)
        return worked

    # -- worker ----------------------------------------------------
    def _execute(self, run_id, faults):
        rec = self.state["runs"][run_id]
        rec["status"] = "RUNNING"
        self.store.save(self.state)
        doc_id = rec["doc_id"]
        try:
            for step in STEPS:
                if step in rec["steps_done"]:
                    continue  # checkpointed: never re-executed
                self._run_step(run_id, step, faults)
                rec["steps_done"].append(step)
                self.store.save(self.state)  # checkpoint
                if faults.get("kill_after") == step:
                    raise WorkerKilled("worker killed after " + step)
        except BadOutput:
            rec["status"] = "FAILED_COMPENSATED"
            rec["error"] = "BadOutput"
            self._compensate(run_id)
            self.store.save(self.state)
            return
        rec["status"] = "COMPLETED"
        self.store.save(self.state)

    def _run_step(self, run_id, step, faults):
        rec = self.state["runs"][run_id]
        doc_id = rec["doc_id"]
        plan = {k: list(v) for k, v in (faults.get("step_faults") or {}).items()}
        attempts = rec["attempts"]
        while True:
            attempts[step] = attempts.get(step, 0) + 1
            try:
                if step == "ingest":
                    doc = DOCS[doc_id]
                    if not doc["text"].strip():
                        raise BadOutput("empty document")
                    rec["staging"] = dict(doc)
                elif step == "extract":
                    f = plan.get("extract", [])
                    if "timeout" in f:
                        f.remove("timeout")
                        from workflow import StepTimeout
                        raise StepTimeout("extract timed out")
                    if "bad_output" in f:
                        f.remove("bad_output")
                        out = {"category": None, "confidence": "high"}
                    else:
                        out = classify(rec["staging"]["text"])
                    if not valid_extraction(out):
                        raise BadOutput("extraction failed its output contract")
                    rec["extraction"] = out
                elif step == "index":
                    if faults.get("kill_during_index") and doc_id not in self.state["index"]:
                        self.state["index"][doc_id] = {"partial": True, "run_id": run_id}
                        self.store.save(self.state)
                        raise WorkerKilled("worker killed during index write")
                    self._commit_index(run_id)
                self.store.save(self.state)
                return
            except Exception as exc:
                if isinstance(exc, WorkerKilled):
                    raise
                if attempts[step] >= MAX_ATTEMPTS:
                    raise
                # transient fault or contract violation: retry
                continue

    def _commit_index(self, run_id):
        rec = self.state["runs"][run_id]
        doc_id = rec["doc_id"]
        existing = self.state["index"].get(doc_id)
        if existing is not None and not existing.get("partial") \
                and existing.get("run_id") == run_id:
            return  # already committed by this run: exactly once
        doc = rec["staging"]
        ext = rec["extraction"]
        summary = doc["text"].split(". ")[0] + "."
        self.state["index"][doc_id] = {
            "summary": summary, "category": ext["category"],
            "key_field": ext["key_field"], "tenant": doc["tenant"],
            "run_id": run_id,
        }
        self.state["index_writes"] += 1

    def _compensate(self, run_id):
        rec = self.state["runs"][run_id]
        doc_id = rec["doc_id"]
        entry = self.state["index"].get(doc_id)
        if entry is not None and entry.get("run_id") == run_id:
            self.state["index"].pop(doc_id, None)
        rec["staging"] = None
        rec["extraction"] = None

    # -- views -------------------------------------------------------
    @property
    def index(self):
        return self.state["index"]

    @property
    def index_writes(self):
        return self.state["index_writes"]

    @property
    def tick(self):
        return self.state["tick"]
