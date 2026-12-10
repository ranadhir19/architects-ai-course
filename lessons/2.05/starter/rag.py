"""The Knowledge Service, end to end — STARTER.

Assemble the stages from 2.01–2.04 and add the two
trust behaviours. The contract (from the lesson):

  KnowledgeService(items)
      items are (chunk_id, doc_id, text) — 2.03's KS_CHUNKS.
      Build the embedder (2.01) and HybridSearch (2.04) over
      them; keep the chunk texts and doc ids by chunk id.

  retrieve(query, top=3) -> [(chunk_id, reranker_score), ...]
      The hybrid search, unchanged.

  answer(query) -> dict with keys
      answer     composed text, or the abstention text
      citations  cited chunk ids, in order, one per cited
                 sentence
      abstained  True when the service declined to answer
      grounded   True when a non-abstained answer verifies
      top_score  the top reranker score retrieval returned
      Generation is extractive: pick the sentences from the
      top retrieved chunks that cover the query best (exact
      term matches at full weight, soft trigram-Dice matches
      at their fraction, as in 2.04's reranker), copy them
      verbatim, and follow each with [chunk_id].
      Abstention: when the top reranker score is below
      ABSTAIN_THRESHOLD, return the abstention text with no
      citations and abstained=True. The bar the lesson sets:
      the threshold must separate the measured score ranges
      of questions.py's two sets — answerable top scores run
      0.5372–1.2500, unanswerable 0.0000–0.2308.

  verify_citations(answer) -> bool
      Every cited chunk exists, and the sentence it follows
      shares at least one content term with that chunk. An
      abstained answer verifies vacuously; an answer with
      no citations does not verify.

  build_service(items) -> KnowledgeService
      The exercise harness's entry point.

Compare against the lesson's measured report
(run ../solution/run_rag.py): 8/8 answerable answered
correctly, 11/11 citations valid, 3/3 unanswerable
abstained.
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


class KnowledgeService:
    def __init__(self, items=None):
        # TODO 1: default to KS_CHUNKS; store texts and doc
        # ids by chunk id; build the embedder and the
        # HybridSearch over (chunk_id, "", text) items.
        raise NotImplementedError

    def retrieve(self, query, top=TOP_CHUNKS):
        # TODO 2: the hybrid search over the chunks.
        raise NotImplementedError

    def answer(self, query):
        # TODO 3: abstain below the threshold; otherwise
        # score the top chunks' sentences against the query,
        # compose the best ones with their citations, and
        # set grounded from verify_citations.
        raise NotImplementedError

    def verify_citations(self, answer):
        # TODO 4: parse the [chunk_id] citations; each chunk
        # must exist and share a content term with the text
        # segment it follows.
        raise NotImplementedError


def build_service(items):
    # TODO 5: return a KnowledgeService over `items`.
    raise NotImplementedError
