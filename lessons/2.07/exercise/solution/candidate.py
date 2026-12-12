"""The exercise solution: filter-then-rank.

The fix is not a stricter post-filter — it is moving
the filter to the only place it can work: before
ranking. The service is built with enforce=True (the
shipped configuration), so for each asker the hybrid
searcher is built over the authorised subset alone and
no unauthorised chunk is ever a ranking candidate.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "solution"))

import service as _svc


def build_service():
    return _svc.build_service(enforce=True)
