"""AIE 2.10 starter: the steps, unpersisted.

The step bodies and the scheduler's shape are given; the
engineering is yours: the orchestrator below keeps its
state in memory and has no resume protocol. Your
exercise: give it a durable state store with a checkpoint
after every step, a durable run registry, a resume
protocol that never re-executes a checkpointed step, and
an exactly-once index commit -- until the resume harness
passes.

Run the harness from lessons/2.10/exercise:
  python3 resume_harness.py --candidate PATH-TO-YOUR-FILE
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "2.09", "solution"))

from workflow import DOCS, classify, valid_extraction  # noqa: E402,F401


class WorkerKilled(Exception):
    pass


class Orchestrator:
    # TODO: add a durable state store (state written to
    # store_dir after every step), a persisted run
    # registry, due-tick scheduling, resume from the last
    # checkpoint, and an index commit counted exactly once
    # per run.
    def __init__(self, store_dir):
        self.store_dir = store_dir
        self.state = {"tick": 0, "runs": {}, "index": {}, "index_writes": 0}

    def submit(self, doc_id, run_id, due_tick=0):
        raise NotImplementedError(
            "register the run durably: registry, due tick, checkpoint")

    def run_record(self, run_id):
        rec = self.state["runs"].get(run_id)
        return rec if rec is not None else {"status": "LOST", "run_id": run_id}

    def advance(self, ticks=1, faults=None):
        raise NotImplementedError("advance the clock and work due runs")

    def work(self, faults=None):
        raise NotImplementedError(
            "execute due runs, checkpointing after every step")

    @property
    def index(self):
        return self.state["index"]

    @property
    def index_writes(self):
        return self.state["index_writes"]

    @property
    def tick(self):
        return self.state["tick"]
