"""The exercise solution: the shipped orchestrator itself.

Every fix is a durability fix, not a workflow fix:
  - every step ends in a checkpoint written to the durable
    store, so a killed worker loses at most the step it was
    inside;
  - the run registry is part of that durable state, so a
    completed run re-submitted after a restart is answered
    DUPLICATE and executes nothing;
  - resume continues at the first step with no checkpoint
    -- completed steps are never re-executed;
  - the index commit is keyed by run_id and counted only
    when it commits, so a kill mid-write still completes
    exactly once.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "solution"))

from orchestrator import Orchestrator  # noqa: F401  (re-exported for the harness)
