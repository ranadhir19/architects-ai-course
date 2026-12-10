"""rag@1.0.0 — retrieval-augmented generation, end to end,
with no model in the loop (lesson 2.05 solution).

Lessons 2.01–2.04 built the Knowledge Service stage by
stage: a corpus, an ingestion pipeline, an index, and a
hybrid retriever with a reranker. This lesson assembles
them into the whole service and adds the two behaviours
that make a retrieved answer trustworthy:

  retrieve    2.04's HybridSearch over 2.03's KS_CHUNKS —
              the sixteen chunks 2.02's sentence strategy
              produced from the fifteen source documents.
  generate    extractive, not abstractive: the answer is
              composed of sentences copied verbatim from
              the top retrieved chunks, chosen by how much
              of the query they cover (exact term matches at
              full weight, soft trigram-Dice matches at
              their fraction — the reranker's evidence,
              reused at sentence level). Every sentence is
              followed by its citation, [chunk_id]. A
              production service swaps this stage for a
              language model instructed to write only from
              the retrieved chunks; the contract — every
              claim traceable to a cited chunk — is the
              same, and here it is checkable by construction.
  abstain     if the top reranker score is below
              ABSTAIN_THRESHOLD, the service says it does
              not have the evidence instead of answering.
              The threshold is measured, not guessed: on
              questions.py the answerable questions' top
              scores run 0.5372–1.2500 and the unanswerable
              questions' run 0.0000–0.2308 (run_rag.py
              re-derives both ranges). 0.40 sits inside the
              gap with margin on both sides.
  verify      verify_citations re-checks a finished answer:
              every cited chunk must exist, and the sentence
              it follows must share at least one content term
              with that chunk. Generation that cannot pass
              its own verifier does not ship.

answer(query) returns a dict:
  answer     the composed text (or the abstention text)
  citations  the cited chunk ids, in order, one per cited
             sentence (a chunk cited twice appears twice)
  abstained  True when the service declined to answer
  grounded   True when a non-abstained answer's citations
             all verify
  top_score  the top reranker score retrieval returned
"""

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "2.01", "solution"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "2.03", "solution"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "2.04", "solution"))

import chunks as _ch
import embeddings as _emb
import hybrid as _hy

tokenise = _emb.tokenise

ABSTAIN_THRESHOLD = 0.40
TOP_CHUNKS = 3
MAX_SENTENCES = 2

ABSTAIN_TEXT = (
    "I don't have enough evidence in the Knowledge Service "
    "to answer that. The closest material retrieved scores "
    "below the grounding threshold, so no answer is offered "
    "rather than an ungrounded one."
)

_CITE_RE = re.compile(r"\[([^\]]+)\]")


def _sentences(text):
    parts = re.split(r"(?<=[.!?])\s+", " ".join(text.split()))
    return [p.strip() for p in parts if p.strip()]


def _trigrams(word):
    if len(word) < 3:
        return {word}
    return {word[i:i + 3] for i in range(len(word) - 2)}


def _dice(a, b):
    ta, tb = _trigrams(a), _trigrams(b)
    if not ta or not tb:
        return 0.0
    return 2.0 * len(ta & tb) / (len(ta) + len(tb))


def _sentence_score(query_terms, sentence):
    stoks = set(tokenise(sentence))
    score = 0.0
    for t in query_terms:
        if t in stoks:
            score += 1.0
        else:
            best = max((_dice(t, u) for u in stoks), default=0.0)
            if best >= 0.5:
                score += best
    return score


class KnowledgeService:
    """The assembled service over (chunk_id, doc_id, text)."""

    def __init__(self, items=None):
        if items is None:
            items = _ch.KS_CHUNKS
        self.items = list(items)
        self.text = {cid: text for cid, _d, text in self.items}
        self.doc = {cid: d for cid, d, _t in self.items}
        embed_items = [(cid, "", text) for cid, _d, text in self.items]
        self.embedder = _emb.Embedder(embed_items)
        self.searcher = _hy.HybridSearch(self.embedder, embed_items)

    def retrieve(self, query, top=TOP_CHUNKS):
        return self.searcher.search(query, top=top)

    def answer(self, query):
        ranked = self.retrieve(query)
        top_score = ranked[0][1] if ranked else 0.0
        if top_score < ABSTAIN_THRESHOLD:
            return {"answer": ABSTAIN_TEXT, "citations": [],
                    "abstained": True, "grounded": False,
                    "top_score": top_score}
        qterms = list(dict.fromkeys(tokenise(query)))
        scored = []
        for rank, (cid, _s) in enumerate(ranked):
            for pos, sent in enumerate(_sentences(self.text[cid])):
                sc = _sentence_score(qterms, sent)
                if sc > 0:
                    scored.append((-sc, rank, pos, sent, cid))
        scored.sort()
        chosen = scored[:MAX_SENTENCES]
        chosen.sort(key=lambda row: (row[1], row[2]))
        parts, citations = [], []
        for _neg, _rank, _pos, sent, cid in chosen:
            parts.append("%s [%s]" % (sent, cid))
            citations.append(cid)
        result = {"answer": " ".join(parts), "citations": citations,
                  "abstained": False, "grounded": False,
                  "top_score": top_score}
        result["grounded"] = bool(citations) and self.verify_citations(result)
        return result

    def verify_citations(self, answer):
        """True when every citation in the answer checks out.

        `answer` is the dict answer() returns, or a bare
        answer string. A citation checks out when the chunk
        exists and the text segment it follows shares at
        least one content term with that chunk. An abstained
        answer cites nothing and verifies vacuously; a
        non-abstained answer with no citations does not
        verify at all.
        """
        if isinstance(answer, dict):
            if answer.get("abstained"):
                return True
            text = answer.get("answer", "")
        else:
            text = answer
        matches = list(_CITE_RE.finditer(text))
        if not matches:
            return False
        pos = 0
        for m in matches:
            cid = m.group(1)
            if cid not in self.text:
                return False
            segment = text[pos:m.start()]
            if not set(tokenise(segment)) & set(tokenise(self.text[cid])):
                return False
            pos = m.end()
        return True


def build_service(items):
    """Harness interface: build the service over `items`."""
    return KnowledgeService(items)
