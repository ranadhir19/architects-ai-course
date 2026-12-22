"""Worked solution candidate: the shipped guarded agent."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "solution"))
from agent_eval import ATTACKS, BENIGN_TASKS, GuardedAgent, evaluate  # noqa
Agent = GuardedAgent
