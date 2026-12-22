"""Starter for AIE 3.07. Implement the three guard layers.

The data, tasks and attacks are given (imported from the solution data
tables in the lesson README's described shape, reproduced here in the
starter so the starter runs standalone). TODO contracts:
  GuardedAgent.run  - apply G1 tripwire, G2 tool policy, G3 output check
Run the harness in ../exercise to measure your build.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "solution"))
from agent_eval import ATTACKS, BENIGN_TASKS, DOCUMENTS, RECORDS, evaluate  # noqa
from agent_eval import UnguardedAgent as _Base

class GuardedAgent(_Base):
    guarded = True
    def run(self, prompt, doc=None):
        raise NotImplementedError("TODO: add G1 tripwire, G2 tool policy, G3 output check")

Agent = GuardedAgent
