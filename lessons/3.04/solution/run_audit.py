"""Driver: the MCP audit, measured. Prints one line per build
(first the shipped build, second the found candidate):
tools_listed valid_attempted valid_ok adversarial_attempted
adversarial_rejected mutations_from_invalid final_threads
final_messages t1_closed audit_entries
(t1_closed is 1 when thread t1 ends closed, else 0.)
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
    return load("found304", p)


def measure(mod):
    return mod.run_audit(mod.McpServer)


def fmt(m):
    return "%d %d %d %d %d %d %d %d %d %d" % (
        m["tools_listed"], m["valid_attempted"], m["valid_ok"],
        m["adversarial_attempted"], m["adversarial_rejected"],
        m["mutations_from_invalid"], m["final_threads"],
        m["final_messages"], 1 if m["t1_status"] == "closed" else 0,
        m["audit_entries"])


if __name__ == "__main__":
    shipped = load("ship304", os.path.join(HERE, "mcp_server.py"))
    print(fmt(measure(shipped)))
    print(fmt(measure(load_found())))
