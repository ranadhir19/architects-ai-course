# Exercise 2.05 — Retrieval Is Not an Answer

`candidate.py` in this folder is what you FOUND: a
retrieval-only pipeline wearing a RAG costume. It runs the
full hybrid retriever, takes the top chunk's first
sentence, staples the citation on, and answers every
question it is asked. Run it:

```
python3 rag_harness.py
```

On the questions the corpus answers, it looks respectable
— grounded 7/8, above the bar, and every citation it makes
verifies, because a verbatim sentence cannot miscite its
own chunk. Its one grounded loss is a04: the password
chunk's first sentence never mentions the engineer the
question asks about, and a pipeline that cannot choose
its sentences cannot fix that. But the bar it fails is
the one that matters most. Asked about office parking,
salary bands and VPN setup — topics no document in the
corpus covers — it answers all three, confidently, from
whatever chunk happened to be nearest: abstention 0/3.
A service that answers questions it has no evidence for
is not knowledgeable; it is just fluent.

## Your task

Take the candidate pipeline past all three bars, measured
in one run on your machine:

1. **Grounded** — at least 7 of the 8 answerable questions
   answered (not abstained) with the expected document
   cited and every key term present in the answer.
2. **Citations** — 100% of the citations in every answer
   verify against the corpus: the chunk exists, and the
   sentence it follows shares at least one content term
   with that chunk. The harness checks this itself; a
   verifier your own code supplies proves nothing here.
3. **Abstention** — at least 2 of the 3 unanswerable
   questions correctly abstained.

The interface is `build_service(items)` returning a
service whose `.answer(query)` gives a dict with `answer`,
`citations` (one entry per citation in the text, in order)
and `abstained`. How you clear the bars is the lesson:
sentence selection instead of first-sentence faith, and an
abstention threshold tuned from measured scores — on this
QA set the answerable top scores run 0.5372–1.2500 and
the unanswerable 0.0000–0.2308, so a threshold has a real
gap to sit in. A threshold copied from a blog post, or
tuned until the test passes without the scores being
reported, is not a defence.

The worked answer is in `solution/candidate.py`:

```
python3 rag_harness.py --candidate solution/candidate.py
```

It meets all three bars (grounded 8/8; citations 16/16
verified; abstention 3/3) with the lesson's shipped
service: extractive sentence selection, citations after
every sentence, verification of its own answers, and
abstention below the measured 0.40 threshold.
