# AIE 3.12 — DPO & RLHF

Preference optimisation, from the RLHF pipeline to DPO's shortcut — taught
on a lab with ground truth: a known true reward generates the held-out
preferences, the training pairs carry a planted annotator verbosity bias,
and every method is scored against what the preferences were supposed to
mean.

- `starter/preference_lab.py` — the world and scoring, with the reward
  model, DPO and RLHF training functions as TODO stubs.
- `solution/preference_lab.py` + `run_lab.py` — the worked lab and its
  measured table.
- `exercise/preference_harness.py` — the five-bar pass-condition harness;
  `exercise/candidate.py` is the naive build (fails by design),
  `exercise/solution/candidate.py` passes.

Standard library only. Run the lab: `python3 solution/run_lab.py`.
Run the harness: `python3 exercise/preference_harness.py --candidate exercise/solution/candidate.py`.
