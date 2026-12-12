"""The eval harness for lesson 2.06 — STARTER.

Measure the 2.05 Knowledge Service; do not vibe-measure
it. The contract (from the lesson):

  build_shipped_service() -> 2.05's service over KS_CHUNKS
      (import rag from ../../2.05/solution, as 2.05's own
      code imports its predecessors).

  evaluate(service) -> report dict with:
      retrieval   hit@1, hit@3, MRR@10 and recall@5 over
                  the eval set's answer-expected items,
                  from retrieve(query, top=10) ranks of
                  the expected documents
      answers     behaviour-correct rate, answer accuracy,
                  abstention accuracy, grounded rate (via
                  the service's verify_citations) and
                  citation validity per occurrence
      judge       a deterministic local judge (term
                  coverage + citation verification — no
                  model call) graded against the gold
                  verdicts: agreement, false passes, false
                  fails
      slices      behaviour-correct per scenario class
      naive       answer accuracy and hit@1 over the
                  answer-expected items only — kept in
                  the report so its blindness is visible

  Gold verdict per item: answer-expected = not abstained,
  an acceptable document cited, every key term present, no
  forbidden term present; abstain-expected = abstained.

Compare against the lesson's measured report
(run ../solution/run_eval.py): behaviour 17/20, abstention
6/9, judge agreement 0.8500 with false passes b04/m02/v04.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "2.03", "solution"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "2.05", "solution"))


def build_shipped_service():
    # TODO 1: build 2.05's shipped service over KS_CHUNKS.
    raise NotImplementedError


def evaluate(service):
    # TODO 2: run every eval-set item through the service;
    # compute gold and judge verdicts per item.
    # TODO 3: aggregate the retrieval metrics, the answer
    # metrics, the judge's grades and the class slices.
    # TODO 4: include the naive metric, labelled as such.
    raise NotImplementedError
