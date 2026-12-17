# Lesson 3.02 — State, Memory & Compaction

Phase 3 (Agent Platform), Lesson 2 of 14 — the thread agent built in 3.01 gains memory.

## Summary

What an agent remembers, what it must forget, and who decides — that decision is a design, and this lesson builds it three ways on the same task suite, over the same deterministic graph world as 3.01:

- Naive memory: the full verbatim history, re-sent in every prompt. Nothing is forgotten, and on long-horizon tasks the prompt grows one entry per step until it crosses the context budget (420 tokens, counted as words of the assembled prompt) and the run dies mid-task.
- Tiered memory (the shipped build): working memory carries only pinned facts, current state and one compaction summary line; episodic memory holds the full verbatim log and the navigation index outside the prompt; compaction folds per-room detail into the summary once it passes ten entries — and pinned facts (required item locations, and any code a notice revealed) are never compacted away.

The suite spans three classes of four tasks each, and the classes are the lesson:

- Short tasks — a handful of rooms. Both designs succeed all four; the naive prompt never gets near the budget (its largest prompt in the class is 277 tokens).
- Long tasks — chains of 28–34 rooms with side closets, and a code revealed at the start that the exit demands at the end. The naive agent fails all four with budget-overflow at a 431-token prompt; the tiered design finishes all four with a largest prompt of 47 tokens and 13 compactions across the class.
- Recall tasks — medium runs whose exit demands a code revealed in an early room. The naive agent still succeeds all four (its largest prompt, 409 tokens, stays under budget); the tiered design succeeds all four because the code was pinned, not merely kept.

Overall on the shipped build: the naive agent succeeds 8 of 12 tasks; the tiered design succeeds 12 of 12, with 18 compactions across the suite and a largest prompt of 47 tokens against the naive agent's 431.

The exercise's found candidate looks identical on short tasks and fails genuinely elsewhere: it keeps observations verbatim in the working set and "compacts" by dropping the oldest half of its entries — pinned facts included, because it has no pins. Its prompts stay bounded (largest 365 tokens), which is what makes it dangerous: the cheap number looks healthy while the code the exit demands was thrown away, and seven of its eight long and recall runs end code-forgotten at the exit door. It passes two bars of five.

## Files

- `starter/memory.py` — the suite, the world engine, the naive design and the agent loop given; the tiered memory to implement.
- `solution/memory.py` — the shipped tiered memory system (working, episodic, compacted).
- `solution/run_memory.py` — the driver: both builds over the whole suite, measured, one line each.
- `exercise/candidate.py` — the found candidate (verbatim working set, drop-oldest compaction, no pins).
- `exercise/memory_harness.py` — the pass-condition harness (five bars, exit 0 only when all pass).
- `exercise/solution/candidate.py` — the worked solution.

## The exercise

Run the long-horizon task until memory breaks a naive agent; show your design surviving it. Reach a candidate for which `memory_harness.py` reports all five bars in one run, exit zero: both designs succeed on the short class; the tiered design alone survives the long class; the tiered design alone survives the recall class with its pinned code intact; the tiered prompt stays inside the budget on every task while the naive prompt crosses it; and the traces carry the memory evidence (pins kept, compactions recorded) with the suite complete and deterministic. Post your five bars and the long-class trace that convinced you in the comments.
