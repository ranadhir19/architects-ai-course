"""The found candidate: the 2.09 workflow given a driver
that calls itself an orchestrator -- a loop in one process
that keeps every run's state in its own memory, runs each
submission the moment it arrives, and checkpoints nothing.

Defects, one per resume class:
  - no durable state: the run record lives in a dict in
    this process; when the worker dies, the record, the
    checkpoints and the registry die with it -- a new
    worker on the same store finds nothing (LOST);
  - no resume protocol: there is nothing to resume from;
  - no durable registry: after a restart, a completed
    run_id is unknown, so re-submitting it executes the
    whole workflow a second time and writes the index
    again;
  - no scheduler: the due tick is accepted and ignored --
    a run executes at submit time, however early.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "2.09", "solution"))
sys.path.insert(0, os.path.join(HERE, "..", "solution"))

from workflow import DOCS, classify, valid_extraction, BadOutput  # noqa: E402
from orchestrator import WorkerKilled  # noqa: E402


class Orchestrator:
    """In-memory only: store_dir is accepted and ignored."""

    def __init__(self, store_dir):
        self.store_dir = store_dir
        self.state = {"tick": 0, "runs": {}, "index": {}, "index_writes": 0}

    def submit(self, doc_id, run_id, due_tick=0):
        if run_id in self.state["runs"]:
            return {"status": "DUPLICATE", "run_id": run_id}
        self.state["runs"][run_id] = {
            "doc_id": doc_id, "status": "SCHEDULED", "due_tick": due_tick,
            "steps_done": [], "attempts": {}, "staging": None,
            "extraction": None, "error": None,
        }
        return {"status": "SCHEDULED", "run_id": run_id}

    def run_record(self, run_id):
        rec = self.state["runs"].get(run_id)
        return rec if rec is not None else {"status": "LOST", "run_id": run_id}

    def advance(self, ticks=1, faults=None):
        self.state["tick"] += ticks
        return self.work(faults=faults)

    def work(self, faults=None):
        faults = faults or {}
        worked = []
        for run_id in sorted(self.state["runs"]):
            rec = self.state["runs"][run_id]
            if rec["status"] in ("COMPLETED", "FAILED_COMPENSATED"):
                continue
            self._execute(run_id, faults)
            worked.append(run_id)
        return worked

    def _execute(self, run_id, faults):
        rec = self.state["runs"][run_id]
        rec["status"] = "RUNNING"
        doc_id = rec["doc_id"]
        for step in ("ingest", "extract", "index"):
            if step in rec["steps_done"]:
                continue
            rec["attempts"][step] = rec["attempts"].get(step, 0) + 1
            if step == "ingest":
                rec["staging"] = dict(DOCS[doc_id])
            elif step == "extract":
                out = classify(rec["staging"]["text"])
                if not valid_extraction(out):
                    raise BadOutput("extraction failed its output contract")
                rec["extraction"] = out
            elif step == "index":
                if faults.get("kill_during_index"):
                    self.state["index"][doc_id] = {"partial": True, "run_id": run_id}
                    raise WorkerKilled("worker killed during index write")
                doc = rec["staging"]
                ext = rec["extraction"]
                summary = doc["text"].split(". ")[0] + "."
                self.state["index"][doc_id] = {
                    "summary": summary, "category": ext["category"],
                    "key_field": ext["key_field"], "tenant": doc["tenant"],
                    "run_id": run_id,
                }
                self.state["index_writes"] += 1
            rec["steps_done"].append(step)
            if faults.get("kill_after") == step:
                raise WorkerKilled("worker killed after " + step)
        rec["status"] = "COMPLETED"

    @property
    def index(self):
        return self.state["index"]

    @property
    def index_writes(self):
        return self.state["index_writes"]

    @property
    def tick(self):
        return self.state["tick"]
