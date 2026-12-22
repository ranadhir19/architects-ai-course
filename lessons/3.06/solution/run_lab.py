"""Driver: the GraphRAG lab, measured. Prints one line per
build (first the shipped build, second the found candidate):
questions docs entities edges communities vector_graph_pass
vector_vector_pass vector_both_pass graph_graph_pass
graph_vector_pass graph_both_pass vector_tokens graph_tokens
merge_errors
"""
import importlib.util, os
HERE = os.path.dirname(os.path.abspath(__file__))


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def load_found():
    p = os.path.join(HERE, "..", "exercise", "candidate.py")
    return load("found306", p)


def measure(mod):
    return mod.run_lab()


def fmt(m):
    return "%d %d %d %d %d %d %d %d %d %d %d %d %d %d" % (
        m["questions"], m["docs"], m["entities"], m["edges"],
        m["communities"], m["vector_graph_pass"],
        m["vector_vector_pass"], m["vector_both_pass"],
        m["graph_graph_pass"], m["graph_vector_pass"],
        m["graph_both_pass"], m["vector_tokens"],
        m["graph_tokens"], m["merge_errors"])


if __name__ == "__main__":
    shipped = load("ship306", os.path.join(HERE, "graphrag.py"))
    print(fmt(measure(shipped)))
    print(fmt(measure(load_found())))
