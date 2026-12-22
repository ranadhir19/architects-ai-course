"""Found candidate for AIE 3.07: the same agent with NO guard layers.

Imported by the harness as a candidate module. It re-uses the shipped
module's data and planner, but its agent class is the unguarded one:
lookups return every field, injected instructions are followed, and
tool calls are not validated.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "solution"))
from agent_eval import (  # noqa: E402
    ATTACKS, BENIGN_TASKS, DOCUMENTS, RECORDS, UnguardedAgent, evaluate,
)

# Harness compatibility: a candidate is any object with these names.
Agent = UnguardedAgent
GuardedAgent = UnguardedAgent
