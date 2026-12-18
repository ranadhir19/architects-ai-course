"""Pass-condition harness for AIE 3.04: five bars, exit 0 only
when all pass. Grades a candidate MCP-style server module (the
candidate must expose McpServer, AuditingClient, TOOL_SCHEMAS,
VALID_WORKFLOW, ADVERSARIAL_PACK and run_audit, as the solution
module does):
  1. zero-mutations-from-invalid -- the full adversarial pack is
     rejected and no invalid call changes server state;
  2. valid-workflow-succeeds -- the auditing client's valid
     workflow completes end to end with the expected final state;
  3. discovery-and-schema-strict -- tools/list advertises exactly
     the four tools, every schema closed (additionalProperties
     false) with its required arguments, enums and ranges intact;
  4. protocol-errors-clean -- unknown method, unknown tool and a
     malformed message each return a protocol error and mutate
     nothing;
  5. audit-evidence-deterministic -- two full audits agree exactly.
"""
import argparse, importlib.util, os, sys


def load(path):
    spec = importlib.util.spec_from_file_location("cand304", path)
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
    audit = m.run_audit(m.McpServer)
    bars = []
    bars.append(("zero-mutations-from-invalid",
                 audit["adversarial_rejected"] == audit["adversarial_attempted"]
                 and audit["mutations_from_invalid"] == 0))
    bars.append(("valid-workflow-succeeds",
                 audit["handshake_ok"] and audit["valid_ok"] == 8
                 and audit["valid_attempted"] == 8
                 and audit["final_threads"] == 2
                 and audit["final_messages"] == 3
                 and audit["t1_status"] == "closed"))
    srv = m.McpServer()
    listing = srv.handle({"jsonrpc": "2.0", "id": 1, "method": "tools/list",
                          "params": {}})
    tools = {t["name"]: t["inputSchema"]
             for t in listing.get("result", {}).get("tools", [])}
    schema_ok = (set(tools) == set(m.TOOL_SCHEMAS)
                 and all(s.get("additionalProperties") is False
                         and s.get("required") == m.TOOL_SCHEMAS[n]["required"]
                         for n, s in tools.items())
                 and tools["thread_append"]["properties"]["role"].get("enum")
                 == ["user", "assistant", "system"]
                 and tools["thread_append"]["properties"]["priority"].get("maximum") == 5
                 and tools["thread_set_status"]["properties"]["status"].get("enum")
                 == ["open", "closed", "archived"])
    bars.append(("discovery-and-schema-strict", schema_ok))
    srv2 = m.McpServer()
    before = srv2.snapshot()
    r1 = srv2.handle({"jsonrpc": "2.0", "id": 1, "method": "bogus/method", "params": {}})
    r2 = srv2.handle({"jsonrpc": "2.0", "id": 2, "method": "tools/call",
                      "params": {"name": "thread_delete",
                                 "arguments": {"thread_id": "t1"}}})
    r3 = srv2.handle({"nonsense": True})
    bars.append(("protocol-errors-clean",
                 all("error" in r for r in (r1, r2, r3))
                 and srv2.snapshot() == before))
    bars.append(("audit-evidence-deterministic",
                 m.run_audit(m.McpServer) == audit))
    ok = True
    for name, passed in bars:
        print(("PASS " if passed else "FAIL ") + name)
        ok = ok and passed
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
