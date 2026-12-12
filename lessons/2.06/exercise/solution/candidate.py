"""The exercise solution: the shipped configuration.

The regression was never in the code — it was one config
value moved without a measurement behind it. The fix is
to restore the threshold 2.05 measured (0.40, inside the
0.2308–0.5372 score gap) and let the harness prove the
restoration: same naive numbers as the regressed
candidate, abstention behaviour restored.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "2.05", "solution"))

import rag as _rag


def build_service(items):
    _rag.ABSTAIN_THRESHOLD = 0.40
    return _rag.build_service(items)
