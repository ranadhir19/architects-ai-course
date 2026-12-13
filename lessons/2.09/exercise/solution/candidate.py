"""The exercise solution: the shipped workflow itself.

Every fix is a control-flow fix, not a model fix:
  - per-step retries under one stated policy absorb
    timeouts and transient crashes;
  - the extraction output contract rejects malformed
    model output before anything indexes it;
  - compensation in reverse order removes every
    artefact a failed run touched -- zero orphans;
  - a completed run_id re-entered is a no-op, so a
    retried submission can never double-index.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "solution"))

from workflow import Workflow  # noqa: F401  (re-exported for the harness)
