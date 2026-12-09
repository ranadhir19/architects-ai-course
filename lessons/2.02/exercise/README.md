# Exercise 2.02 — The Pack That Fails Quietly

`candidate.py` in this folder is what you FOUND: the way most
retrieval demos ingest. Fixed-size chunks, and any document it
cannot handle is skipped. Run it:

```
python3 ingest_harness.py
```

It passes the retrieval bar — 5/5 on the clean set — and
misses the other two completely. Of the six adversarial
documents it detects none: the empty upload and the scanned
form are skipped without a word (silent), the mojibake export
is chunked as if it were text, the headerless table is chunked
as prose, the duplicate is ingested a second time, and the
oversized log dump is chunked without a flag. Its chunks also
carry no provenance: index and character offset are -1, so no
answer the system gives can ever be traced back to a source
position. On the clean set none of this shows. That is the
point of the pack.

## Your task

Rebuild the candidate on the lesson's shipped stack
(`../solution/ingest.py`), or write your own behind the same
interface, until all three bars pass:

1. **Detection** — every adversarial failure reported by
   name (EMPTY, NO_TEXT_LAYER, ENCODING_GARBAGE,
   TABLE_NO_HEADER, DUPLICATE, OVERSIZED), and a report line
   for every input document: none silent.
2. **Provenance** — every chunk carries its document id, its
   index, its character offset and its strategy.
3. **Retrieval** — your chosen strategy, embedded with the
   2.01 TF-IDF embedder, wins the right document on at
   least 4 of the 5 probe questions.

Then defend your chunker choice in writing, with the numbers
from `../solution/run_ingest.py`: fixed 16 chunks and 5/5,
sentence 16 and 5/5, structural 33 and 4/5 (its title-only
chunks are keyword-dense; ks-03's title outranks the ks-02
body chunk on q2, 0.4775 over 0.4254). A defence that names
the trade-off your choice accepts beats a defence that
claims there isn't one.

The worked answer is in `solution/candidate.py`:

```
python3 ingest_harness.py --candidate solution/candidate.py
```

It meets all three bars (6/6 detected, 0 silent; provenance
complete; sentence strategy, top-1 5/5).
