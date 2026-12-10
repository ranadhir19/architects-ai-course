"""A found RAG candidate — retrieval with a stapler.

The pipeline retrieves with the full 2.04 hybrid stack,
takes the top chunk's first sentence, staples its citation
on, and calls that an answer. There is no sentence
selection (the first sentence is the answer, relevant or
not), no citation verification (the citation is trusted
because retrieval produced it), and no abstention: every
question gets an answer, including the ones the corpus
knows nothing about. On questions the corpus answers it
can look convincing. The harness measures the rest.

Interface the harness expects:
  build_service(items) -> a service with .answer(query)
  returning {answer, citations, abstained}.
"""

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "2.01", "solution"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "2.03", "solution"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "2.04", "solution"))

import embeddings as _emb
import hybrid as _hy


class RetrievalOnlyService:
    def __init__(self, items):
        self.text = {cid: t for cid, _d, t in items}
        embed_items = [(cid, "", t) for cid, _d, t in items]
        self.embedder = _emb.Embedder(embed_items)
        self.searcher = _hy.HybridSearch(self.embedder, embed_items)

    def answer(self, query):
        cid, _score = self.searcher.search(query, top=1)[0]
        first = re.split(r"(?<=[.!?])\s+",
                         " ".join(self.text[cid].split()))[0]
        return {"answer": "%s [%s]" % (first, cid),
                "citations": [cid], "abstained": False}


def build_service(items):
    return RetrievalOnlyService(items)
