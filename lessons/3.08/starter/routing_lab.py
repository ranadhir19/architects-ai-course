"""Starter for AIE 3.08. The lab data and the fake tiers are given (imported
from the solution module so the starter runs standalone); your work is the
two decisions the lesson is about:
  route(prompt)            - the keyword router (TODO: it currently sends
                             everything to the large tier)
  SemanticCache.lookup     - the critical-token guard (TODO: naive lookup)
Run ../exercise/routing_harness.py to measure your build."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "solution"))
import routing_lab as _lab
from routing_lab import FULL, TRAPS, WORKLOAD, REPEATS, PRICES, CAPABLE, call, vec, cos, critical  # noqa

def route(prompt):
    raise NotImplementedError("TODO: keyword router - prove/design/derive to large; compare/explain why/summarise to medium; else small")

class SemanticCache(_lab.SemanticCache):
    def lookup(self, task):
        raise NotImplementedError("TODO: add the critical-token guard to the naive lookup")
