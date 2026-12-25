# Starter — AIE 3.11

`lora_lab.py` gives you the seeded records-desk world, the frozen base
model, and the prompting baseline (few-shot prototype correction).
Implement `_train_adapters()` -- full-batch gradient descent for the
low-rank update on the frozen base -- and `measure()`: the before/after
table over LoRA ranks 1, 2, 4 and 8, the 4-bit quantised base, QLoRA at
rank 8, and the full-space ceiling. Then run the exercise harness.
