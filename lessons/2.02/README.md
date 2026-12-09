# Lesson 2.02 — Chunking & Document Ingestion

Phase 2 (Knowledge Service), Lesson 2 of 14.

## Summary

Lesson 2.01 embedded twelve clean documents. Real ingestion
never receives clean documents, and parsing is where retrieval
systems quietly die: a chunker cannot rescue text that was
never extracted, and an index cannot cite a chunk whose origin
was never recorded. This lesson builds the Service's ingestion
pipeline end to end. Fifteen source documents go in — the
twelve from 2.01 plus an HTML page, a table exported as text,
and a PDF text layer with line-break hyphenation and a
ligature — and provenance-carrying chunks come out: every
chunk knows its document, its index, its character offset and
the strategy that cut it. Three chunking strategies are
switchable, because the unit of retrieval is a design
decision: fixed character windows cut 16 chunks, sentence
packing cuts 16, structural splitting cuts 33. Measured with
the 2.01 embedder on the five probe questions, fixed and
sentence both score top-1 5/5; structural scores 4/5, and the
miss is instructive — structural makes each document's title
its own chunk, titles are keyword-dense, and ks-03's title
chunk outranks the ks-02 body chunk that actually answers q2
(0.4775 over 0.4254). Then the adversarial pack: six documents
carrying six named failures — EMPTY, NO_TEXT_LAYER,
ENCODING_GARBAGE, TABLE_NO_HEADER, DUPLICATE, OVERSIZED. The
pipeline detects and reports all six and lets none fail
silently: a rejected document produces zero chunks on purpose
and a line in the report, never zero chunks by accident.

## What was built

- `documents.py` — the fifteen source documents in their raw
  received shapes, plus the six-document adversarial pack,
  each entry naming the failure it carries.
- `ingest.py` — extraction per format (HTML tags stripped,
  table rows rebuilt as header-named fields, PDF text
  de-hyphenated and ligatures repaired), failure detection
  (empty, no text layer, replacement-character ratio,
  headerless table, content-hash duplicate, oversized), the
  three chunkers, and the ingest report.
- `run_ingest.py` — the measured report: chunk counts per
  strategy, the adversarial verdicts, provenance check, and
  retrieval top-1 per strategy. All numbers re-derived by
  `validate.py` check 16.

## The exercise

Ingest the adversarial pack with a candidate of your own (or
repair the found one): pass = every failure detected and
named, none silent, every chunk carrying provenance, and a
chunker choice defended with retrieval numbers — not
preference. See `exercise/README.md`.

## Next

2.03 Vector Search & Indexing takes these chunks as its
input: the index is built over chunks, not documents, and
recall is measured against brute force over the same chunks.
