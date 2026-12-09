"""The Knowledge Service ingestion pipeline (lesson 2.02 solution).

Raw documents in -> provenance-carrying chunks out, with a report
that names every failure. The pipeline's one non-negotiable rule:
nothing fails silently. A document that cannot be ingested still
appears in the report, with its failure code, and produces zero
chunks on purpose -- never zero chunks by accident.

Three chunking strategies are switchable, because the unit of
retrieval is a design decision, not a default:
  fixed      -- character windows with overlap (the naive baseline)
  sentence   -- whole sentences packed up to a character budget
  structural -- split on document structure first (title, table
                rows, paragraphs), then pack; a chunk never mixes
                two table rows or two documents' sections
"""

import hashlib
import re
from dataclasses import dataclass, field

MAX_DOC_CHARS = 8000          # above this a document is OVERSIZED
GARBAGE_RATIO = 0.02          # replacement-char ratio -> garbage
NO_TEXT_MARKER = "NO TEXT LAYER"


@dataclass
class Chunk:
    doc_id: str
    index: int
    strategy: str
    char_start: int
    text: str

    @property
    def chunk_id(self):
        return "%s#%s:%d" % (self.doc_id, self.strategy, self.index)


@dataclass
class DocReport:
    doc_id: str
    status: str                 # "ok" or "rejected"
    issues: list = field(default_factory=list)
    chunks: int = 0


def _garbage_ratio(text):
    if not text:
        return 0.0
    bad = sum(1 for ch in text if ch == "\ufffd"
              or (ord(ch) < 32 and ch not in "\n\t"))
    return bad / len(text)


def extract(doc_id, fmt, title, payload):
    """Format-specific extraction. Returns (text, issues)."""
    issues = []
    if not payload or not payload.strip():
        return "", ["EMPTY"]
    if NO_TEXT_MARKER in payload:
        return "", ["NO_TEXT_LAYER"]
    if fmt == "html":
        text = re.sub(r"<[^>]+>", " ", payload)
        text = re.sub(r"\s+", " ", text).strip()
    elif fmt == "table":
        lines = [ln.strip() for ln in payload.strip().splitlines()
                 if ln.strip()]
        header = None
        rows = []
        for i, ln in enumerate(lines):
            cells = [c.strip() for c in ln.split("|")]
            if i == 0 and any(not c.replace("_", "").isalnum()
                              or "_" in c for c in cells) \
                    and all(not c.isdigit() for c in cells):
                header = cells
            else:
                rows.append(cells)
        if header is None:
            issues.append("TABLE_NO_HEADER")
            header = ["col_%d" % (i + 1) for i in range(len(rows[0]))] \
                if rows else []
        out = []
        for row in rows:
            out.append("; ".join("%s: %s" % (h, v)
                                 for h, v in zip(header, row)))
        text = "\n".join(out)
    elif fmt == "pdf_text":
        text = payload.replace("-\n", "")          # de-hyphenate
        text = text.replace("\ufb01", "fi").replace("\ufb02", "fl")
        text = re.sub(r"\s+", " ", text).strip()
    else:
        text = re.sub(r"\s+", " ", payload).strip()
    if _garbage_ratio(text) > GARBAGE_RATIO:
        issues.append("ENCODING_GARBAGE")
        return "", issues
    return text, issues


def chunk_fixed(text, size=280, overlap=60):
    out, start = [], 0
    while start < len(text):
        out.append((start, text[start:start + size]))
        if start + size >= len(text):
            break
        start += size - overlap
    return out


def _sentences(text):
    parts = re.split(r"(?<=[.!?])\s+", text)
    return [p for p in parts if p.strip()]


def chunk_sentence(text, budget=280):
    out, cur, cur_start, pos = [], "", 0, 0
    for sent in _sentences(text):
        at = text.find(sent, pos)
        if cur and len(cur) + 1 + len(sent) > budget:
            out.append((cur_start, cur))
            cur, cur_start = "", at
        if not cur:
            cur_start = at
        cur = (cur + " " + sent).strip() if cur else sent
        pos = at + len(sent)
    if cur:
        out.append((cur_start, cur))
    return out


def chunk_structural(title, text, budget=280):
    """Split on structure: title line, table rows (one per line),
    then sentence-pack within each block. Blocks never merge."""
    blocks = [title] + [ln for ln in text.split("\n") if ln.strip()]
    out = []
    for block in blocks:
        if len(block) <= budget:
            at = text.find(block) if block != title else 0
            out.append((max(at, 0), block))
        else:
            base = text.find(block)
            for start, piece in chunk_sentence(block, budget):
                out.append((base + start, piece))
    return out


STRATEGIES = ("fixed", "sentence", "structural")


def chunk_text(doc_id, title, text, strategy):
    if strategy == "fixed":
        pieces = chunk_fixed(text)
    elif strategy == "sentence":
        pieces = chunk_sentence(text)
    elif strategy == "structural":
        pieces = chunk_structural(title, text)
    else:
        raise ValueError("unknown strategy: " + strategy)
    return [Chunk(doc_id, i, strategy, start, piece)
            for i, (start, piece) in enumerate(pieces)]


def ingest(docs, strategy="structural", seen_hashes=None):
    """Ingest (doc_id, fmt, title, payload) tuples.

    Returns (chunks, reports). Every input document gets a report;
    rejected documents contribute zero chunks and a named issue.
    Duplicate detection is by content hash across the whole run,
    including documents ingested by earlier calls when seen_hashes
    is shared.
    """
    if seen_hashes is None:
        seen_hashes = {}
    chunks, reports = [], []
    for doc_id, fmt, title, payload in docs:
        text, issues = extract(doc_id, fmt, title, payload)
        digest = hashlib.sha256(
            re.sub(r"\s+", " ", payload or "").strip()
            .encode("utf-8")).hexdigest()
        if digest in seen_hashes and not issues:
            issues = ["DUPLICATE"]
        if len(payload or "") > MAX_DOC_CHARS and not issues:
            issues = ["OVERSIZED"]
        if issues:
            reports.append(DocReport(doc_id, "rejected", issues, 0))
            continue
        seen_hashes[digest] = doc_id
        made = chunk_text(doc_id, title, text, strategy)
        chunks.extend(made)
        reports.append(DocReport(doc_id, "ok", [], len(made)))
    return chunks, reports
