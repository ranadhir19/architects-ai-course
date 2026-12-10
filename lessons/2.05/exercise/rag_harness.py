"""Lesson 2.05 exercise harness — three bars, all measured.

  grounded      at least 7 of the 8 answerable questions in
                ../solution/questions.py are answered (not
                abstained) with the expected document among
                the cited chunks' documents and every key
                term present in the answer text
  citations     100% of the citations in every answer the
                candidate gives (answerable and unanswerable
                alike) verify against the corpus: the chunk
                exists, and the sentence it follows shares at
                least one content term with that chunk —
                checked here, independently of any verifier
                the candidate ships
  abstention    at least 2 of the 3 unanswerable questions
                are correctly abstained

Interface the candidate must provide:
  build_service(items) -> a service with .answer(query)
  returning a dict with keys answer (str), citations
  (list of chunk ids) and abstained (bool). `items` is
  2.03's KS_CHUNKS: (chunk_id, doc_id, text).

Usage: python3 rag_harness.py [--candidate PATH]
Exit 0 only when all three bars are met.
"""

import argparse
import importlib.util
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "solution"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "2.01", "solution"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "2.03", "solution"))

import embeddings
import chunks as ch
import questions as qs

GROUNDED_BAR = 7
ABSTENTION_BAR = 2

TEXT = {cid: t for cid, _d, t in ch.KS_CHUNKS}
BY_DOC = {cid: d for cid, d, _t in ch.KS_CHUNKS}
_CITE_RE = re.compile(r"\[([^\]]+)\]")


def load_candidate(path):
    spec = importlib.util.spec_from_file_location("candidate", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def citations_verify(res):
    """(checked, bad) for one answer dict, checked here."""
    text = res.get("answer", "")
    matches = list(_CITE_RE.finditer(text))
    cited = list(res.get("citations", []))
    if res.get("abstained"):
        return len(matches) == 0 and len(cited) == 0, 0 if not matches and not cited else 1
    bad = 0
    if [m.group(1) for m in matches] != cited:
        bad += 1
    pos = 0
    for m in matches:
        cid = m.group(1)
        if cid not in TEXT:
            bad += 1
        elif not set(embeddings.tokenise(text[pos:m.start()])) & set(embeddings.tokenise(TEXT[cid])):
            bad += 1
        pos = m.end()
    return bad == 0, bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--candidate", default=os.path.join(HERE, "candidate.py"))
    args = ap.parse_args()
    cand = load_candidate(args.candidate)
    svc = cand.build_service(list(ch.KS_CHUNKS))

    grounded = 0
    for _qid, query, want, terms in qs.ANSWERABLE:
        res = svc.answer(query)
        cited_docs = {BY_DOC[c] for c in res.get("citations", []) if c in BY_DOC}
        toks = set(embeddings.tokenise(res.get("answer", "")))
        if (not res.get("abstained") and want in cited_docs
                and all(t in toks for t in terms)):
            grounded += 1

    checked_bad = 0
    checked_total = 0
    abstained_ok = 0
    all_questions = [q for _i, q, _w, _t in qs.ANSWERABLE] + [q for _i, q in qs.UNANSWERABLE]
    for query in all_questions:
        res = svc.answer(query)
        _ok, bad = citations_verify(res)
        checked_bad += bad
        checked_total += len(_CITE_RE.findall(res.get("answer", "")))
    for _qid, query in qs.UNANSWERABLE:
        if svc.answer(query).get("abstained"):
            abstained_ok += 1

    citations_ok = checked_bad == 0
    ok = True
    for label, passed, detail in (
        ("grounded", grounded >= GROUNDED_BAR,
         "answerable grounded %d/%d (bar %d)"
         % (grounded, len(qs.ANSWERABLE), GROUNDED_BAR)),
        ("citations", citations_ok,
         "citations verified %d/%d, %d bad (bar 100%%)"
         % (checked_total - checked_bad, checked_total, checked_bad)),
        ("abstention", abstained_ok >= ABSTENTION_BAR,
         "unanswerable abstained %d/%d (bar %d)"
         % (abstained_ok, len(qs.UNANSWERABLE), ABSTENTION_BAR)),
    ):
        print("%s %s — %s" % ("PASS" if passed else "FAIL", label, detail))
        ok = ok and passed
    print("OVERALL:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
