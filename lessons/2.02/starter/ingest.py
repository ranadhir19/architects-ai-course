"""The Knowledge Service ingestion pipeline — STARTER.

Fill in the three stages. The contract (from the lesson):

  extract(doc_id, fmt, title, payload) -> (text, issues)
      Format-specific extraction for text / html / table /
      pdf_text. Detects EMPTY, NO_TEXT_LAYER and
      ENCODING_GARBAGE.

  chunk_text(doc_id, title, text, strategy) -> [Chunk]
      Three switchable strategies: "fixed", "sentence",
      "structural". Every chunk carries provenance.

  ingest(docs, strategy) -> (chunks, reports)
      Every input document gets a report. A rejected document
      contributes zero chunks AND a named issue — never zero
      chunks in silence. Also detects DUPLICATE (content hash)
      and OVERSIZED, and TABLE_NO_HEADER inside extract.

Compare your numbers against the lesson's measured report:
16 chunks (fixed), 16 (sentence), 33 (structural); retrieval
top-1 5/5, 5/5, 4/5; adversarial pack 6/6 detected, 0 silent.
"""

from dataclasses import dataclass, field

MAX_DOC_CHARS = 8000
GARBAGE_RATIO = 0.02
NO_TEXT_MARKER = "NO TEXT LAYER"
STRATEGIES = ("fixed", "sentence", "structural")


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
    status: str
    issues: list = field(default_factory=list)
    chunks: int = 0


def extract(doc_id, fmt, title, payload):
    raise NotImplementedError("extract: see the contract above")


def chunk_text(doc_id, title, text, strategy):
    raise NotImplementedError("chunk_text: see the contract above")


def ingest(docs, strategy="structural", seen_hashes=None):
    raise NotImplementedError("ingest: see the contract above")
