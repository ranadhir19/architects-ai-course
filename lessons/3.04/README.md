# Lesson 3.04 — MCP & Tool Ecosystems

Phase 3 (Agent Platform), Lesson 4 of 14 — the thread agent built in 3.01, given memory in 3.02 and a harness in 3.03 now shares its tools through a protocol: a strict-schema MCP-style server, and a client that audits it.

## Summary

The Model Context Protocol is modelled here as JSON-RPC-style messages — `initialize`, `tools/list`, `tools/call` — handled in process, standard library only, with no external MCP SDK, so every validation decision is visible in the code. The server owns the thread agent's shared state (named threads, their messages and their status) and exposes four tools — `thread_create`, `thread_append`, `thread_set_status`, `thread_read` — each with a strict input schema: required arguments, exact types, enum and range constraints, and no additional properties. A call is validated against the full schema before it executes; a rejected call never mutates state.

The auditing client (a labelled scripted fake policy: a fixed, deterministic call sequence standing in for a model) runs a valid workflow and then attacks the server with an adversarial pack of fourteen invalid calls:

- Shipped server: the valid workflow succeeds 8 of 8 calls; all 14 adversarial calls are rejected; mutations from invalid calls: 0. Final state: 2 threads, 3 messages, thread t1 closed. The audit log holds 24 entries.
- Found candidate: it advertises the same strict schemas and checks presence, type and string length — but never checks enum membership or numeric range. Four adversarial calls violate only an enum or a range (a role of root, priorities of 0 and 99, a status of deleted); all four execute and mutate real state. Only 10 of 14 adversarial calls are rejected, the final state is corrupted (6 messages, thread t1 left with the invented status), and it passes three bars of five.

The lesson's discipline, in one line: a schema is a promise the server must enforce, not a description it publishes — discovery (`tools/list`) tells the client what the rules are, and only server-side enforcement makes them true. Extension T7 (MCP Testing) treats this as a discipline of its own: discovery testing, input validation testing, error handling testing and security testing of MCP servers.

## Files

- `starter/mcp_server.py` — protocol handling, schemas, the valid workflow and the adversarial pack given; the validation and execution contracts to implement (TODO, raising NotImplementedError).
- `solution/mcp_server.py` — the shipped strict server and auditing client.
- `solution/run_audit.py` — the driver: both builds audited, measured, one line each.
- `exercise/candidate.py` — the found candidate (presence/type/length validation; enum and range never checked).
- `exercise/mcp_harness.py` — the pass-condition harness (five bars, exit 0 only when all pass).
- `exercise/solution/candidate.py` — the worked solution (byte copy of the solution server module).

## The exercise

Attack your own server with the adversarial call pack. Reach a candidate for which `mcp_harness.py` reports all five bars in one run, exit zero — above all, zero mutations from invalid calls. Post your five bars and your audit numbers (adversarial calls rejected, mutations from invalid calls) in the comments.
