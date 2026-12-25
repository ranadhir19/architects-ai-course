"""Exercise solution candidate for AIE 3.10: continuous batching with paged
KV allocation, plus the tuning sweep."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "solution"))
from serving_lab import measure  # noqa

def evaluate():
    return measure()
