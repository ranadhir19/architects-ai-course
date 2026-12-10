# Lesson 2.05 — RAG, End to End

Phase 2 (Knowledge Service), Lesson 5 of 14.

## Summary

Lessons 2.01–2.04 built the Knowledge Service one stage at
a time: a corpus, an ingestion pipeline, an index, and a
hybrid retriever with a reranker. This lesson assembles
them into the whole service — ingestion to answer — and
adds the two behaviours that decide whether a retrieved
answer can be trusted: citation and abstention.

Generation here is extractive, not abstractive. There is
no language model in the loop: the answer is composed of
sentences copied verbatim from the top retrieved chunks,
selected by how much of the query each sentence covers —
the reranker's own evidence (exact terms at full weight,
soft trigram matches at their fraction) reused at sentence
level — and every sentence is followed by its citation,
`[chunk_id]`. A production service swaps this stage for a
model instructed to write only from the retrieved chunks;
the contract is identical, and here it is checkable by
construction: `verify_citations` re-reads a finished
answer and confirms that every cited chunk exists and that
the sentence it follows actually shares terms with it.

Abstention is measured, not vibes. On the lesson's QA set
(eight answerable questions, three on topics the corpus
does not contain — office parking, salary bands, VPN
setup), the answerable questions' top reranker scores run
0.5372–1.2500 and the unanswerable questions' run
0.0000–0.2308. The service abstains below 0.40, inside
that gap with margin on both sides, and the measured
result is the whole set answered straight: 8/8 answerable
answered correctly (expected document cited, key terms
present), 11/11 answers with valid citations, 3/3
unanswerable abstained. The honest wrinkle is in the
composition: the second sentence of an answer is chosen by
coverage alone, so it sometimes comes from a neighbouring
chunk (a01's answer pairs the refund window with the
escalation sentence that also covers *payment* and
*refund*). It is grounded and cited — and it is exactly
the kind of drift a reader should be able to see, which
is what the citations are for.

## What was built

- `questions.py` — the QA set: eight answerable questions
  (expected document plus the key terms a grounded answer
  must contain), reusing the 2.01 probes and the 2.04 hard
  set's proven wins, and three unanswerable questions
  verified absent from the corpus.
- `rag.py` — KnowledgeService: 2.04's HybridSearch over
  2.03's KS_CHUNKS, extractive sentence selection with
  citations, the measured abstention threshold (0.40),
  and `verify_citations`.
- `run_rag.py` — the measured report: per-question
  expected vs top retrieved document, top score, and the
  answer-correct / citations-valid / abstention-correct
  verdicts, plus the score ranges the threshold sits in.

## The exercise

Take a retrieval-only pipeline — top chunk, first
sentence, citation stapled on, an answer for everything —
past three bars: at least 7/8 answerable grounded, 100%
of citations verified, at least 2/3 unanswerable
abstained. See `exercise/README.md`.

## Next

2.06 Evaluation & Failure Analysis measures this service
properly: golden sets, retrieval and answer metrics, and
judges — measurement taught before optimisation, against
the system this lesson just built.
