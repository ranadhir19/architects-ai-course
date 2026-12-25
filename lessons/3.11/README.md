# AIE 3.11 — LoRA & QLoRA

Adapt the thread agent to a specialised task -- routing records-desk
items into six queues -- with low-rank adapters instead of full
fine-tuning, and price the adaptation honestly: accuracy before and
after, trainable parameters, and memory, all measured on a held-out set
in the evaluation discipline of lesson 3.07. The exercise's pass
condition is the planning path's own: beat the prompting baseline, or
show honestly that you could not -- either result, evidenced, passes.
This pack contains the evidenced version of both outcomes: rank 1
genuinely fails to beat the prompting baseline, and the failure is
diagnosed (the task's true update is rank 4) and fixed by re-run at
rank 4.

- `starter/lora_lab.py` — the seeded world, frozen base and prompting
  baseline, with adapter training left as a TODO.
- `solution/lora_lab.py` + `solution/run_lab.py` — the worked build and
  its measured adaptation table.
- `exercise/lora_harness.py` — the pass-condition harness (five bars);
  `exercise/candidate.py` is the naive prompting-only build (fails by
  design); `exercise/solution/candidate.py` is the worked solution.

Honesty notes: this is a training-dynamics simulation in plain Python on
a synthetic seeded task -- a small linear model standing in for the
thread agent's model -- not a fine-tune of a real transformer. It
measures what LoRA itself claims (parameter counts, memory footprints,
before/after accuracy under a held-out eval) on a task whose true update
rank is known exactly. Memory is counted from parameter counts times
bits plus quantiser scales. Every number in the lesson video is
re-derived from this pack by validate.py (check_harness_311).
