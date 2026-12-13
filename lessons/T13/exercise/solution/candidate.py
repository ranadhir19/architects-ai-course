"""The exercise solution: the shipped control plane itself.

Every fix is a supervision fix, not a dispatch fix:
  - the watchdog polls the pool and corrects the ledger
    from what it observes, so a job is never reported on
    ledger state alone;
  - each observed failure is diagnosed against a declared
    taxonomy before anything is done about it;
  - repairs are bounded per class -- one proven repair, a
    lifetime attempt cap, and escalation when the cap is
    spent;
  - a heal counts only when a later observation shows the
    job healthy (two-phase verification);
  - gate evidence is accepted only when the hash of the
    bundle the worker received matches the hash of the
    bundle that was sent.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "solution"))

from healer import ControlPlane  # noqa: F401  (re-exported for the harness)
