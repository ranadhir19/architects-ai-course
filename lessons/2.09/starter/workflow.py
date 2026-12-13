"""AIE 2.09 starter: the three steps, unwired.

The step bodies are given; the engineering is yours:
the runner below calls each step exactly once and
trusts whatever comes back. Your exercise: give the
runner a retry policy, an output contract on the
extract step, compensation for partial failure, and
idempotent re-entry -- until the chaos harness passes.

Run the harness from lessons/2.09/exercise:
  python3 chaos_harness.py --candidate PATH-TO-YOUR-FILE
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "solution"))

from workflow import DOCS, classify  # noqa: F401


class Workflow:
    # TODO: add a retry policy (how many attempts, for
    # which faults), an output contract for extract,
    # compensation for each completed step, and a
    # completed-run registry for idempotent re-entry.
    def __init__(self):
        self.staging = {}
        self.extractions = {}
        self.index = {}
        self.completed_runs = {}
        self.index_writes = 0

    def run(self, doc_id, run_id, faults=None):
        raise NotImplementedError("wire the runner: retries, contract, compensation, idempotency")

    def orphans(self, doc_id):
        n = 0
        if doc_id in self.staging and doc_id not in self.index:
            n += 1
        if doc_id in self.extractions and doc_id not in self.index:
            n += 1
        if doc_id in self.index and self.index[doc_id].get("partial"):
            n += 1
        return n
