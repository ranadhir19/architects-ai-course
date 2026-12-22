# Lesson 3.06 — GraphRAG

Phase 3 (Agent Platform), Lesson 6 of 14 — the thread agent's Knowledge Service gains a second retrieval shape beside it: a graph walked from a named entity, for the questions whose evidence is a set of relationships rather than a pile of chunks.

## Summary

Two retrieval systems answer the same fixed suite of fifteen questions over one small original corpus of eighteen machine and procedure documents. Five questions are graph-shaped (their evidence is spread over three documents, or reached only by walking an edge the question never words), five are vector-shaped (their answer lives in one uncoded operator note), and five are shared (one direct governs fact, worded the way its document words it). Every policy is a labelled scripted fake (a fixed, deterministic procedure standing in for a model), standard library only, so every number below re-derives exactly.

- Vector baseline — every document is one chunk, scored by keyword overlap, top two chunks kept. It grounds one of five graph questions, five of five vector questions and five of five shared questions: 449 counted tokens (words of the kept chunks plus the question's words).
- GraphRAG — rule-based extraction pulls seventeen coded entities and thirteen stated relations (governs, uses) into a graph with four communities. Local search walks two hops from the question's named entity; global search answers the collection-wide question from pre-written community reports. It grounds five of five graph questions, zero of five vector questions — the notes state no coded relation, so the graph cannot see them; that loss is structural, and it is reported, not edited out — and five of five shared questions: 213 counted tokens, zero merge errors.

The worked case study is the manufacturing assistant recorded in the course planning path (added 2026-12-18): answering "which procedures govern this machine?" for a named machine — local search, with the machine as entry point — and collection-wide questions from community reports — global search — as described in the AWS case write-up of Novo Nordisk's manufacturing process documents (attributed there; this lab is the channel's own build over its own corpus, and its numbers are this lab's). The case's failure mode is this lesson's honesty anchor, and it is planted in the exercise: a resolver that normalises a machine code by stripping its trailing letter merges AP-7B into AP-7 — sixteen entities, three communities, one merge error — the merged node inherits the junior press's procedure, and the two questions that name the junior press lose their only fact (graph class four of five, shared class four of five).

## Files

- `starter/graphrag.py` — corpus, suite, vector baseline, community builder and metrics given; the four contracts to implement (TODO, raising NotImplementedError): resolve, extract, local_facts, global_facts.
- `solution/graphrag.py` — the shipped GraphRAG system and the vector baseline.
- `solution/run_lab.py` — the driver: both builds measured, one line each.
- `exercise/candidate.py` — the found candidate (merging resolver; everything else shipped).
- `exercise/graphrag_harness.py` — the pass-condition harness (five bars, exit 0 only when all pass).
- `exercise/solution/candidate.py` — the worked solution (byte copy of the solution graphrag module).

## The exercise

Measure where graphs win and where they lose. Reach a candidate for which `graphrag_harness.py` reports all five bars in one run, exit zero — and write the defended verdict the harness cannot write for you: it must state, from your own run, the per-class split (graph-class, vector-class and shared results for BOTH systems) AND the entity-resolution state of your build (merge errors, and what a merge would attach to what), and conclude, from those two records, which retrieval shape your Knowledge Service should route each question class to. Post your five bars, your per-class split and your verdict in the comments.
