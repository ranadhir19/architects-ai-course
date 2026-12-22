"""Pass-condition harness for AIE 3.06: five bars, exit 0 only
when all pass. Grades a candidate graphrag module (the candidate
must expose run_lab, run_vector, run_graph, build_graph,
QUESTIONS and DOCS, as the solution module does):
  1. graph-beats-vector-on-graph-questions -- the graph system
     fully grounds every graph-class question, and more of
     them than the vector baseline grounds;
  2. vector-beats-graph-on-vector-questions -- the vector
     baseline fully grounds every vector-class question, and
     more of them than the graph grounds (the graph's loss is
     measured, not edited out);
  3. shared-questions-parity -- on the both class the two
     systems tie exactly, all five grounded by each;
  4. entity-resolution-clean -- zero merge errors in the
     shipped build's extraction;
  5. graphrag-evidence-deterministic -- two full lab runs
     agree exactly, and the graph's shape (entities, edges,
     communities) re-derives from the corpus.
"""
import argparse, importlib.util, os, sys


def load(path):
    spec = importlib.util.spec_from_file_location("cand306", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--candidate", default=None)
    a = ap.parse_args()
    path = a.candidate or os.path.join(os.path.dirname(__file__),
                                       "candidate.py")
    m = load(path)
    lab = m.run_lab()
    bars = []
    bars.append(("graph-beats-vector-on-graph-questions",
                 lab["graph_graph_pass"] == lab["class_size"]
                 and lab["graph_graph_pass"] > lab["vector_graph_pass"]))
    bars.append(("vector-beats-graph-on-vector-questions",
                 lab["vector_vector_pass"] == lab["class_size"]
                 and lab["vector_vector_pass"] > lab["graph_vector_pass"]))
    bars.append(("shared-questions-parity",
                 lab["graph_both_pass"] == lab["vector_both_pass"]
                 == lab["class_size"]))
    bars.append(("entity-resolution-clean",
                 lab["merge_errors"] == 0))
    bars.append(("graphrag-evidence-deterministic",
                 m.run_lab() == lab and lab["entities"] > 0
                 and lab["edges"] > 0 and lab["communities"] > 0))
    ok = True
    for name, passed in bars:
        print(("PASS " if passed else "FAIL ") + name)
        ok = ok and passed
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
