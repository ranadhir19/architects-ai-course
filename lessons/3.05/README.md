# Lesson 3.05 — Multi-Agent Coordination

Phase 3 (Agent Platform), Lesson 5 of 14 — the thread agent built in 3.01, given memory in 3.02, a harness in 3.03 and shared tools in 3.04 now gains a second agent, and the lesson prices that decision instead of assuming it.

## Summary

Two systems answer the same fixed suite of twelve questions over three sources — a handbook, an incident log and a release log. Six questions need one source; three need two; three need three. Every agent's policy is a labelled scripted fake (a fixed, deterministic procedure standing in for a model), standard library only, so every number below re-derives exactly.

- Baseline — a single retriever plus reranker: one call per question, every source's chunks pooled, scored by keyword overlap, reranked, top two chunks kept. It fully grounds all six single-source questions and three of the six multi-source questions — the two-source ones. On a three-source question its two-chunk context cannot hold all the evidence at once. Twelve calls, 541 tokens, 120 time-units.
- Coordinated — a supervisor (aggregator) plans which sources a question needs; one specialist per needed source reaches its own source through an MCP-style tool; findings return through a shared state contract (fixed keys, fixed types, one findings slot per source, validated before the merge); the supervisor merges them into one grounded answer with sources cited. It fully grounds all twelve questions. Forty-five calls, 1,335 tokens, 180 time-units: the coordination tax is 33 extra calls and 794 extra tokens — about two and a half times the baseline's token bill — paid on every question, earned only on the multi-source half of the suite.

The worked case study is multi-agent retrieval: the aggregator-and-specialists build above is the multi-agent RAG pattern, and the single-retriever-plus-reranker is its control. The cost evidence carried into the exercise is Anthropic's published figure, attributed as vendor evidence: multi-agent systems use about 15x the tokens of a chat interaction (Anthropic Engineering, "How we built our multi-agent research system", June 2025). This lab's own measured ratio is smaller — the lab is the measurement, the vendor figure is the claim it is compared against.

The exercise's second price is diversity. Agents instantiated from the same model make correlated errors, so a fleet's effective independent minds are N_eff = N / (1 + (N − 1)ρ): two agents at error correlation ρ = 0.50 are worth 4/3 independent minds, and 10,000 agents at ρ = 0.50 are worth about two. A verdict that prices headcount without pricing correlation has not priced the second agent.

The found candidate shows the failure mode: a swarm sharing one bare dictionary, every specialist writing into the same single finding slot with an uncontracted note key and no validation. Single-source questions survive (six of six); multi-source questions collapse (zero of six fully grounded — each specialist overwrites the last), with 30 contract violations counted.

## Files

- `starter/coordination.py` — sources, suite, baseline, contract class, cost model and metrics given; the four coordination contracts to implement (TODO, raising NotImplementedError).
- `solution/coordination.py` — the shipped supervisor-plus-specialists system and the baseline.
- `solution/run_lab.py` — the driver: both builds measured, one line each.
- `exercise/candidate.py` — the found candidate (contract-free swarm; one shared finding slot, overwrites, stray keys).
- `exercise/coordination_harness.py` — the pass-condition harness (five bars, exit 0 only when all pass).
- `exercise/solution/candidate.py` — the worked solution (byte copy of the solution coordination module).

## The exercise

Measure whether the second agent earned its cost. Reach a candidate for which `coordination_harness.py` reports all five bars in one run, exit zero — and write the defended verdict the harness cannot write for you: it must state the measured coordination overhead (extra calls and extra tokens) AND the correlation-adjusted value of the added agent (N_eff at your stated ρ), and conclude, from those two numbers, whether the second agent earned its cost on this suite. Post your five bars, your overhead numbers and your verdict in the comments.
