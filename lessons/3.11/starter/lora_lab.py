"""Starter for AIE 3.11. The seeded world, the frozen base model and the
prompting baseline are given (imported from the solution module so the
starter runs standalone); your work is the adaptation the lesson is about:
  _train_adapters(...)  - full-batch gradient descent for the low-rank
                          update B @ A on the frozen base (TODO: stub
                          returns the zero update)
  measure()             - the before/after table: base, prompting, LoRA
                          ranks 1/2/4/8, the quantised base, QLoRA rank 8,
                          and the full-space ceiling (TODO)
Run ../exercise/lora_harness.py to measure your build."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "solution"))
import lora_lab as _lab
from lora_lab import WORLD, TOTAL_PARAMS, TRUE_RANK, trainable_params, memory_bytes  # noqa

def _train_adapters(base_train_logits, train_x, train_y, rank):
    raise NotImplementedError("TODO: gradient descent on cross-entropy for B @ A; A random, B zero at init; base frozen")

def measure():
    raise NotImplementedError("TODO: score base, prompting, LoRA ranks 1/2/4/8, quantised base, QLoRA-8 and the ceiling on the held-out set")
