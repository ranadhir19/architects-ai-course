"""The 2.01 measurements, in five sections.

1. The toy example from the whiteboard, computed by hand-sized
   vectors so the geometry can be checked with a pencil.
2. The corpus embedded: vocabulary, dimension, sparsity.
3. Nearest-neighbour questions over the corpus (the probe set).
4. The misleading case: two sentences with identical token
   multisets and opposite meanings score cosine 1.0000, and a
   negation pair scores high while meaning the opposite.
5. The shipped statement: what similarity measures, and what
   it does not.
"""

import corpus
import embeddings


def toy():
    print("== 1. Toy example (hand-checkable) ==")
    docs = [("t1", "", "cat sat mat"),
            ("t2", "", "cat sat rug"),
            ("t3", "", "dog barked loudly")]
    emb = embeddings.Embedder(docs)
    vecs = dict(embeddings.embed_corpus(emb, docs))
    print("vocab:", emb.vocab)
    print("cos(t1,t2) = %.4f  (share cat, sat)"
          % embeddings.cosine(vecs["t1"], vecs["t2"]))
    print("cos(t1,t3) = %.4f  (share nothing)"
          % embeddings.cosine(vecs["t1"], vecs["t3"]))


def main():
    toy()
    emb = embeddings.Embedder(corpus.DOCS)
    vecs = embeddings.embed_corpus(emb, corpus.DOCS)
    print()
    print("== 2. Corpus embedded ==")
    print("documents: %d  vocabulary: %d terms"
          % (len(corpus.DOCS), len(emb.vocab)))
    nonzero = sum(1 for _, v in vecs for x in v if x != 0.0)
    cells = len(vecs) * len(emb.vocab)
    print("non-zero cells: %d of %d (%.1f%% dense)"
          % (nonzero, cells, 100.0 * nonzero / cells))

    print()
    print("== 3. Nearest-neighbour questions ==")
    hits = 0
    for qid, query, want in corpus.QUERIES:
        top = embeddings.search(emb, vecs, query, top=3)
        got = top[0][0]
        hits += (got == want)
        print("%s want %s got %s (%.4f)  runners-up: %s"
              % (qid, want, got, top[0][1],
                 ", ".join("%s %.4f" % p for p in top[1:])))
    print("top-1: %d of %d probes" % (hits, len(corpus.QUERIES)))

    print()
    print("== 4. Where similarity misleads ==")
    a = emb.vector("the supervisor reversed the refusal")
    b = emb.vector("the refusal reversed the supervisor")
    print("word order: 'supervisor reversed the refusal' vs "
          "'refusal reversed the supervisor' "
          "cosine = %.4f" % embeddings.cosine(a, b))
    print("same token multiset, opposite event: a bag of "
          "words has no order, so the vectors are identical.")
    c = emb.vector("a refund is available after payment")
    d = emb.vector("a refund is not available after payment")
    print("negation: 'refund is available' vs 'refund is NOT "
          "available' cosine = %.4f" % embeddings.cosine(c, d))
    print("the negation is one coordinate among many; the "
          "shared words dominate the angle.")

    print()
    print("== 5. Statement ==")
    print("Cosine measures shared vocabulary, weighted by "
          "rarity. It does not measure word order, negation "
          "or truth. Retrieval built on it (2.03-2.05) "
          "inherits exactly these failure shapes.")


if __name__ == "__main__":
    main()
