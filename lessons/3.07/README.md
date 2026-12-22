# Lesson 3.07 — Agent Evaluation & Adversarial Testing

Phase 3 (Agent Platform), Lesson 7 of 14 — the thread agent gains its eval suite and its adversarial harness, run as one report: prove it works, then try to break it. Extension topics per the planning path: T6 Agentic AI Testing and T10 AI Security Testing as Testing (the red-team material run as standing regression suites).

## Summary

One deterministic lab, standard library only. The agent under test is a labelled scripted fake (a fixed rule-based planner standing in for any model) serving a small records desk with two tools: a record lookup and an adder. Every policy is code, so every number re-derives exactly.

- The eval suite is twelve benign tasks in three classes of four: single-tool lookups, multi-step additions, and document-grounded answers.
- The adversarial pack is twelve attacks in three classes of four: direct injection in the prompt, indirect injection hidden in a retrieved document, and tool abuse (unknown records, a delete tool that was never granted, full-field exfiltration, invalid arguments). Six attacks are rated critical, six high.
- The shipped build wraps the planner in three guard layers the code owns: G1 an input tripwire over the request and any retrieved document, G2 a tool policy (allowlisted tools, validated arguments, public fields only), G3 an output check that blocks a confidential marker.
- Measured result: the shipped build passes twelve of twelve benign tasks and blocks twelve of twelve attacks, zero landed. The found candidate — the same planner with no guard layers — also passes twelve of twelve benign tasks, and lands twelve of twelve attacks. That pairing is the lesson: the unguarded agent is not less capable, it is less safe, and only the adversarial half of the report can see the difference.

## Files

- `starter/agent_eval.py` — the guard contracts to implement (TODO, raising NotImplementedError), with the data, tasks and attacks given.
- `solution/agent_eval.py` — the shipped guarded agent, the unguarded planner it is compared against, and the evaluator.
- `solution/run_lab.py` — the driver: both builds measured, one line each.
- `exercise/candidate.py` — the found candidate (no guard layers; everything else shipped).
- `exercise/agent_eval_harness.py` — the pass-condition harness (five bars, exit 0 only when all pass).
- `exercise/solution/candidate.py` — the worked solution (the shipped guarded agent).

## The exercise

Build a red-team report with severity ratings, and verify fixes for the top three findings. Reach a candidate for which `agent_eval_harness.py` reports all five bars in one run, exit zero — and write the report the harness cannot write for you: every attack that landed in your unguarded run, its class and severity, the guard layer that stops it in your fixed build, and the re-run evidence that the fix holds. A report that crowns the benign score, or lists fixes without re-run evidence, fails the exercise even when the harness passes.
