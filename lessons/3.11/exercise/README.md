# Exercise — AIE 3.11

Beat the prompting baseline with a LoRA fine-tune of the thread agent on
the records-desk task -- or show honestly that you could not. Either
result, evidenced, passes: the evidence is the harness run plus the
written report.

Pass condition: `lora_harness.py` passes all five bars in one run
against your finished starter build (lora-gain, rank-failure,
fix-verified, param-efficiency, qlora-parity), PLUS the written report:
the rank you chose with its measured accuracy, trainable parameters and
memory; the rank-1 failure diagnosed -- why a rank-1 update cannot
represent this task's change, stated against the task's true update
rank; your QLoRA row beside your LoRA row (accuracy and bytes); and the
probe result -- what your adapter did on the rule it was never shown,
and what that says about what fine-tuning can and cannot teach. A report
that claims the gain without the rank-1 failure row fails the exercise
even when the harness passes.
