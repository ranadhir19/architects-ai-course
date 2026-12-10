"""The exercise solution: the lesson's shipped service.

The full pipeline from ../solution/rag.py — hybrid
retrieval, extractive sentence selection with citations,
measured abstention, and citation verification. It answers
the answerable set from the chunks it cites, verifies
every citation it makes, and declines the questions the
corpus cannot support instead of stapling the nearest
chunk to them.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "solution"))

import rag as _rag


def build_service(items):
    return _rag.build_service(items)
