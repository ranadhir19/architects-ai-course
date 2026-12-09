"""A found ingestion candidate — the way most RAG demos ingest.

Fixed-size chunks, documents it cannot handle are skipped, and
the report lists only what succeeded. It looks fine on the clean
set. The harness shows what it does to the adversarial pack.

Interface the harness expects:
  STRATEGY            the candidate's chosen chunking strategy
  run(docs)           -> (chunks, reports)
      chunks:  dicts with doc_id, index, strategy, char_start, text
      reports: dicts with doc_id, issues (list of failure codes)
"""

STRATEGY = "fixed"


def _chunks_for(doc_id, text, size=280, overlap=60):
    out, start = [], 0
    while start < len(text):
        out.append(text[start:start + size])
        if start + size >= len(text):
            break
        start += size - overlap
    return out


def run(docs):
    chunks, reports = [], []
    for doc_id, fmt, title, payload in docs:
        if not payload or not payload.strip():
            continue                      # skipped, unreported
        if "NO TEXT LAYER" in payload:
            continue                      # skipped, unreported
        text = " ".join(payload.split())
        if not text:
            continue
        made = _chunks_for(doc_id, text)
        for piece in made:
            chunks.append({"doc_id": doc_id, "index": -1,
                           "strategy": STRATEGY, "char_start": -1,
                           "text": piece})
        reports.append({"doc_id": doc_id, "issues": []})
    return chunks, reports
