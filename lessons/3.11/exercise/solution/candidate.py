"""Exercise solution candidate for AIE 3.11: the full measured adaptation
table from the solution lab (prompting baseline, LoRA ranks, QLoRA)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "solution"))
from lora_lab import measure  # noqa

def evaluate():
    return measure()
