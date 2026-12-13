"""The exercise solution: the shipped serving layer.

Every fix is in the serving layer; the retrieval core
was never the problem:

  - the query-only answer cache is GONE — the app is
    stateless, each request answered from its own
    (query, tenant, role);
  - no lock, no sleep: requests are served as they
    arrive, concurrently;
  - /v1/ask/stream genuinely streams, sentence by
    sentence, first chunk first;
  - /v1/search exists, retrieval only, under its own
    lower latency budget.

That is exactly the lesson's solution app, so this
candidate builds it through the solution's own factory.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "solution"))

import app as _app


def create_app():
    return _app.create_app()
