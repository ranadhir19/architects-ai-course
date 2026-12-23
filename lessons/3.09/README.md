# AIE 3.09 — Quantization

Run one small linear scoring model for the thread agent at four precisions
and price each one honestly: FP32 (the reference), INT8 with per-row scales,
INT4 with per-row scales, and INT4 with a single global scale — the naive
build, kept because it fails, and its failure is the lesson.

- `starter/quant_lab.py` — the lab data and reference model, with the two
  quantisers left as TODOs.
- `solution/quant_lab.py` + `solution/run_lab.py` — the worked build and
  its measured precision table.
- `exercise/quant_harness.py` — the pass-condition harness (five bars);
  `exercise/candidate.py` is the naive global-scale-only build (fails by
  design); `exercise/solution/candidate.py` is the worked exercise solution.

Honesty notes: quantisation is simulated in plain Python floats (each weight
is rounded to its precision's representable step), so the numbers measure
quantisation error and decision flips, not a hardware kernel; memory is
counted from parameter count times bits plus the scales each scheme stores;
speed is a counted memory-bound model (FP32 bytes divided by the scheme's
bytes), not a wall-clock benchmark. Every number in the lesson video is
re-derived from this pack by validate.py (check_harness_309).
