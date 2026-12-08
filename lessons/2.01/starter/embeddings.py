"""Starter — your task is to build this module.

The corpus is in corpus.py (the Knowledge Service document
set). Implement, from the lesson's whiteboard:

  tokenise(text)        lower-case, split on non-letters,
                        drop stopwords — but NOT the negation
                        words (no, not, never): dropping them
                        is a measured defect, not a tidy-up
  Embedder(docs)        vocabulary + smoothed idf per term
  Embedder.vector(text) tf * idf, L2-normalised
  cosine(a, b)          dot product of unit vectors
  search(...)           nearest neighbours by cosine

The bar is the exercise harness in ../exercise/ — your
implementation, wired as its candidate, must meet all three
bars. The worked solution is in ../solution/.
"""
