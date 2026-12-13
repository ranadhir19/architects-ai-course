"""The found candidate: a three-step document workflow
written the way workflows are usually first written --
each step called once, outputs trusted, nothing undone
when a step fails halfway.

Defects, one per chaos class:
  - no retries: a single timeout fails the whole run;
  - no output contract: a malformed extraction is
    indexed as happily as a good one;
  - no compensation: a crash after a partial index
    write leaves the partial entry -- and the staged
    document and extraction -- behind as orphans;
  - no idempotency: re-submitting a completed run
    indexes the document a second time.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "solution"))

from workflow import DOCS, StepTimeout, StepCrash, classify


class Workflow:
    def __init__(self):
        self.staging = {}
        self.extractions = {}
        self.index = {}
        self.completed_runs = {}
        self.index_writes = 0

    def run(self, doc_id, run_id, faults=None):
        plan = {k: list(v) for k, v in (faults or {}).items()}
        attempts = {"ingest": 0, "extract": 0, "index": 0}
        try:
            attempts["ingest"] += 1
            f = plan.get("ingest", [])
            if "timeout" in f:
                raise StepTimeout("ingest timed out")
            self.staging[doc_id] = dict(DOCS[doc_id])

            attempts["extract"] += 1
            f = plan.get("extract", [])
            if "timeout" in f:
                raise StepTimeout("extract timed out")
            if "bad_output" in f:
                out = {"category": None, "confidence": "high"}
            else:
                out = classify(self.staging[doc_id]["text"])
            self.extractions[doc_id] = out  # trusted, unchecked

            attempts["index"] += 1
            f = plan.get("index", [])
            doc = self.staging[doc_id]
            if "crash_after_write" in f:
                self.index[doc_id] = {"partial": True}
                self.index_writes += 1
                raise StepCrash("worker died after a partial index write")
            self.index[doc_id] = {
                "summary": doc["text"].split(". ")[0] + ".",
                "category": out.get("category"),
                "key_field": out.get("key_field"),
                "tenant": doc["tenant"]}
            self.index_writes += 1
        except (StepTimeout, StepCrash) as exc:
            return {"status": "FAILED", "attempts": attempts,
                    "error": type(exc).__name__}
        return {"status": "COMPLETED", "attempts": attempts,
                "result": self.index[doc_id]}

    def orphans(self, doc_id):
        n = 0
        if doc_id in self.staging and doc_id not in self.index:
            n += 1
        if doc_id in self.extractions and doc_id not in self.index:
            n += 1
        if doc_id in self.index and self.index[doc_id].get("partial"):
            n += 1
        return n
