"""Starter for AIE 3.10. The workload and the two allocators are given
(imported from the solution module so the starter runs standalone); your
work is the serving loop the lesson is about:
  simulate(schedule, alloc, ...)  - the step loop: admission, prefill,
                                    decode, completion, release (TODO:
                                    stub runs static + contiguous only)
Run ../exercise/serving_harness.py to measure your build."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "solution"))
import serving_lab as _lab
from serving_lab import workload, PagedAllocator, ContiguousAllocator, NREQ, MAX_OUT, KV_TOKENS  # noqa

def simulate(schedule="continuous", alloc="paged", max_seqs=16, block=16, kv_tokens=KV_TOKENS):
    raise NotImplementedError("TODO: admit FCFS under the slot and memory caps; one prefill step, then one token per step; refill freed slots the next step in continuous mode; release blocks at completion")

def measure():
    raise NotImplementedError("TODO: run all four schedule/alloc combinations plus the tuning sweep")
