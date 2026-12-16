# Lesson 3.01 — ReAct & Planning Patterns

Phase 3 (Agent Platform), Lesson 1 of 14 — the first Phase 3 lesson, opening the agentic strand after the Phase 2 Capstone.

## Summary

Phase 3 builds one system — the Agent Platform — and its thread agent is born in this lesson, twice. The same agent, the same task suite, two control patterns:

- ReAct: interleave thought, action and observation. Decide the next step from the current observation, act, observe again. No upfront plan; one policy call per step.
- Plan-and-execute: search a complete plan before acting — one planning call — then execute it in order, without replanning.

The policy in both patterns is a scripted fake policy, labelled as such in the code: deterministic rules standing in for a model, so every number here reproduces with the standard library alone. The patterns are what is measured, not the policy. The world is a directed graph of rooms and doors; a run succeeds when the agent reaches the exit holding every required item, and some tasks close a corridor mid-run, after a fixed number of actions, on an identical schedule for both patterns.

The suite spans three classes of four tasks each, and the classes are the lesson:

- Stable tasks — nothing changes mid-run. Both patterns succeed all four; plan-and-execute wins on cost: 4 planning calls against ReAct's 31 step calls across the class.
- Volatile tasks — the corridor on the planned route closes mid-run. ReAct observes the closure and reroutes, succeeding all four; the rigid plan walks into the closed corridor and fails all four.
- Trap tasks — the greedy nearest-item route opens with a one-way slide that strands the second item, and the globally correct route's corridor closes mid-run with a detour beside it. ReAct's greed falls down the slide; the plan's route is invalidated. Both patterns fail all four — the measured case for the hybrid (plan, monitor, replan) that later Phase 3 lessons build toward.

Overall on the shipped build: ReAct succeeds 8 of 12 tasks at 77 policy calls; plan-and-execute succeeds 4 of 12 at 12 calls. Neither number is a verdict on its own — the per-class split is the verdict, and every run returns its trace as evidence.

The exercise's found candidate looks identical on stable tasks and fails genuinely elsewhere: its ReAct loop decides from the starting snapshot and never re-observes, and its plan-and-execute build quietly replans whenever execution fails — a hybrid in disguise whose own traces expose it. It passes two bars of five.

## Files

- `starter/agents.py` — the suite, the world engine and the pattern contracts; the two patterns to implement.
- `solution/agents.py` — the shipped patterns (ReAct loop + state-space planner).
- `solution/run_patterns.py` — the driver: both builds over the whole suite, measured, one line each.
- `exercise/candidate.py` — the found candidate (snapshot ReAct, replanning "plan").
- `exercise/pattern_harness.py` — the pass-condition harness (five bars, exit 0 only when all pass).
- `exercise/solution/candidate.py` — the worked solution.

## The exercise

Find the task class where each pattern loses, with traces as evidence. Reach a candidate for which `pattern_harness.py` reports all five bars in one run, exit zero: both patterns succeed on the stable class with the plan cheaper in calls; ReAct alone survives the volatile class; both patterns fail the trap class; traces carry each pattern's promised evidence; and the suite is complete and deterministic. Post your five bars and the trap-class trace that convinced you in the comments.
