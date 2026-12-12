"""A found candidate — the 2.05 service with ONE config
change, planted as this lesson's regression.

A teammate "tuned" the service so it would "answer more
questions": the abstention threshold was lowered from the
measured 0.40 to 0.05. Retrieval is untouched, generation
is untouched, every answerable question is answered
exactly as before — and the service now answers questions
the corpus knows nothing about, from whatever chunk
happens to be nearest.

The naive metric cannot see this change (run
../solution/run_eval.py --service found, and compare the
naive line with the shipped run). The full harness can.
Your job in the exercise is to catch it with the harness,
name the slice it lives in, and restore the measured
configuration.

Interface the harness expects:
  build_service(items) -> the 2.05 service interface
  (.answer(query) / .retrieve(query, top)).
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "2.05", "solution"))

import rag as _rag

REGRESSED_ABSTAIN_THRESHOLD = 0.05


def build_service(items):
    _rag.ABSTAIN_THRESHOLD = REGRESSED_ABSTAIN_THRESHOLD
    return _rag.build_service(items)
