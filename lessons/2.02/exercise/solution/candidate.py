"""The exercise solution: the lesson's pipeline, defended.

Chunker choice: "sentence". The measured defence (run_ingest.py):
fixed and sentence both reach retrieval top-1 5/5 on the probe
set; structural reaches 4/5 because its title-only chunks are
keyword-dense and outrank the body chunk that answers q2.
Sentence packing keeps whole statements inside one chunk at the
same retrieval score as fixed windows, without cutting a
sentence in half — so it is the default until 2.03 measures
recall against an index, where the choice is revisited with
numbers, not preference.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "solution"))

import ingest as _ingest

STRATEGY = "sentence"


def run(docs):
    chunks, reports = _ingest.ingest(docs, STRATEGY)
    return (
        [{"doc_id": c.doc_id, "index": c.index,
          "strategy": c.strategy, "char_start": c.char_start,
          "text": c.text} for c in chunks],
        [{"doc_id": r.doc_id, "issues": list(r.issues)}
         for r in reports],
    )
