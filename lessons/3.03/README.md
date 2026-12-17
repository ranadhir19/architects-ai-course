# Lesson 3.03 — Agent Harness Engineering

Phase 3 (Agent Platform), Lesson 3 of 14 — the thread agent built in 3.01 and given memory in 3.02 gains the runtime around it.

## Summary

The policy never changes in this lesson. What changes, one factor at a time, is the harness — the engineered wrapper that dispatches the policy's tool calls, recovers from its errors, holds its state and assembles its context — measured by a controlled ablation on the same deterministic graph world as 3.01 and 3.02:

- Dispatch validation (strict vs loose): strict checks every proposed call before it executes — a move target must be adjacent, an item used must be held, a submitted code must match the revealed code. Loose dispatch executes as proposed, and the invalid calls the suite's misleading notices propose mutate the world.
- Error recovery (retry-with-feedback vs fail-fast): a transient tool failure is returned to the policy, which retries and succeeds — or the first error ends the run.
- State handling (checkpointed vs volatile): state is snapshotted every step, so an injected mid-run crash resumes where it stopped — or the crash restarts the run from zero while the step budget keeps counting, and the budget runs out.
- Context assembly (budgeted vs full-history): pinned facts, current state and a summary line, as in 3.02's tiered design — or every observation re-sent verbatim until the prompt crosses the budget (420 tokens, counted as words of the assembled prompt).

The suite spans five classes of four tasks each — clean, validation, recovery, crash and context — and the ablation varies one factor at a time off the all-factors-on baseline:

- Baseline (all factors on): 20 of 20 tasks succeed, with 0 mutations, 4 retries, 4 crash resumes and a largest prompt of 47 tokens.
- Validation off: the validation class falls from 4 of 4 to 0 of 4 and 4 invalid calls mutate the world; every other class is unchanged (16 of 20 overall).
- Recovery off: the recovery class falls from 4 of 4 to 0 of 4 on the first transient error; every other class is unchanged (16 of 20 overall).
- Checkpointing off: the crash class falls from 4 of 4 to 0 of 4, restarted from zero until the step budget runs out; every other class is unchanged (16 of 20 overall).
- Budgeted context off: the context class falls from 4 of 4 to 0 of 4 with a largest prompt of 431 tokens; every other class is unchanged (16 of 20 overall).
- The control factor — the retry limit, one retry against three — measures no effect at all: 20 of 20 at both settings, identical in every class. With feedback, the first retry is the one that matters; the limit everyone argues about is not the factor doing the work.

The exercise's found candidate looks strict — every call is "validated" — but its move check validates only that the target argument is present and a non-empty string, never that the target is adjacent. Its other three checks are real, so it matches the shipped build on the use and submission traps; on the two move traps the invalid call sails through, executes, and strands the agent in a room with no doors. It succeeds 18 of 20 at baseline with 2 mutations already present, and passes three bars of five.

## Files

- `starter/harness.py` — the suite, the world engine, the agent loop and the all-off pass-through harness given; the four factors and the ablation runner to implement.
- `solution/harness.py` — the shipped harness (the four switchable factors and the control).
- `solution/run_harness.py` — the driver: both builds over the full ablation, measured, one line each.
- `exercise/candidate.py` — the found candidate (presence-only move validation).
- `exercise/harness_harness.py` — the pass-condition harness (five bars, exit 0 only when all pass).
- `exercise/solution/candidate.py` — the worked solution.

## The exercise

Run the controlled ablation; report the factor with the largest measured effect and the one everyone assumes matters but does not. Reach a candidate for which `harness_harness.py` reports all five bars in one run, exit zero: with every factor on, all five classes succeed; with validation off, the validation class collapses and the invalid calls visibly mutate the world (and never mutate it with validation on); retry-with-feedback saves the injected transient failures that fail-fast loses; checkpointed state survives the injected crashes that volatile state loses; and the ablation evidence is complete and deterministic — the context factor discriminating the same way, the retry-limit control measuring no difference, the suite complete at twenty tasks. Post your five bars, your per-factor numbers and the control result in the comments.
