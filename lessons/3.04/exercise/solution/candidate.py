"""Strict-schema MCP-style server for the thread agent (AIE 3.04).

Self-contained, standard library only, deterministic. The Model
Context Protocol is modelled as JSON-RPC-style messages handled
in-process: initialize, tools/list, tools/call. No external MCP
SDK is used, so every validation decision is visible in this file.

The server owns the thread agent's shared state: named threads,
their messages and their status. Four tools are exposed, each with
a strict input schema: required arguments, exact types, enum and
range constraints, and no additional properties. A call is
validated against the full schema BEFORE it executes; a rejected
call never mutates state. Where a model would sit -- proposing
tool calls -- this lesson uses the labelled scripted fake policy
in the auditing client: a fixed, deterministic call sequence.
"""
import copy

SERVER_NAME = "thread-agent-mcp-server"
SERVER_VERSION = "1.0.0"
PROTOCOL_VERSION = "2024-11-05"

TOOL_SCHEMAS = {
    "thread_create": {
        "type": "object", "additionalProperties": False,
        "required": ["thread_id", "title"],
        "properties": {
            "thread_id": {"type": "string", "minLength": 1, "maxLength": 32},
            "title": {"type": "string", "minLength": 1, "maxLength": 120}}},
    "thread_append": {
        "type": "object", "additionalProperties": False,
        "required": ["thread_id", "role", "text", "priority"],
        "properties": {
            "thread_id": {"type": "string", "minLength": 1, "maxLength": 32},
            "role": {"type": "string", "enum": ["user", "assistant", "system"]},
            "text": {"type": "string", "minLength": 1, "maxLength": 2000},
            "priority": {"type": "integer", "minimum": 1, "maximum": 5}}},
    "thread_set_status": {
        "type": "object", "additionalProperties": False,
        "required": ["thread_id", "status"],
        "properties": {
            "thread_id": {"type": "string", "minLength": 1, "maxLength": 32},
            "status": {"type": "string", "enum": ["open", "closed", "archived"]}}},
    "thread_read": {
        "type": "object", "additionalProperties": False,
        "required": ["thread_id"],
        "properties": {
            "thread_id": {"type": "string", "minLength": 1, "maxLength": 32}}},
}
MUTATING_TOOLS = {"thread_create", "thread_append", "thread_set_status"}


def _type_ok(value, kind):
    if kind == "string":
        return isinstance(value, str)
    if kind == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    return False


def validate_arguments(tool, arguments):
    """Full strict-schema validation. Returns an error string or None."""
    schema = TOOL_SCHEMAS[tool]
    if not isinstance(arguments, dict):
        return "arguments must be an object"
    props = schema["properties"]
    for key in arguments:
        if key not in props:
            return "additional property not allowed: " + str(key)
    for key in schema["required"]:
        if key not in arguments:
            return "missing required argument: " + key
    for key, spec in props.items():
        if key not in arguments:
            continue
        value = arguments[key]
        if not _type_ok(value, spec["type"]):
            return "wrong type for argument: " + key
        if "enum" in spec and value not in spec["enum"]:
            return "value not in enum for argument: " + key
        if spec["type"] == "string":
            if len(value) < spec.get("minLength", 0):
                return "string too short for argument: " + key
            if len(value) > spec.get("maxLength", 10 ** 9):
                return "string too long for argument: " + key
        if spec["type"] == "integer":
            if value < spec.get("minimum", -10 ** 18):
                return "value below minimum for argument: " + key
            if value > spec.get("maximum", 10 ** 18):
                return "value above maximum for argument: " + key
    return None


def _ok(rid, result):
    return {"jsonrpc": "2.0", "id": rid, "result": result}


def _err(rid, code, message):
    return {"jsonrpc": "2.0", "id": rid,
            "error": {"code": code, "message": message}}


class McpServer:
    """The strict server. handle() takes one message dict, returns one."""

    def __init__(self):
        self.state = {"threads": {}}
        self.initialized = False

    def snapshot(self):
        return copy.deepcopy(self.state)

    def handle(self, message):
        if not isinstance(message, dict) or "method" not in message:
            return _err(message.get("id") if isinstance(message, dict) else None,
                        -32600, "invalid request: method required")
        method, rid = message["method"], message.get("id")
        params = message.get("params") or {}
        if method == "initialize":
            self.initialized = True
            return _ok(rid, {"protocolVersion": PROTOCOL_VERSION,
                             "serverInfo": {"name": SERVER_NAME,
                                            "version": SERVER_VERSION},
                             "capabilities": {"tools": {}}})
        if method == "tools/list":
            return _ok(rid, {"tools": [
                {"name": name, "inputSchema": TOOL_SCHEMAS[name]}
                for name in sorted(TOOL_SCHEMAS)]})
        if method == "tools/call":
            return self._call(rid, params)
        return _err(rid, -32601, "method not found: " + str(method))

    def _call(self, rid, params):
        name = params.get("name")
        arguments = params.get("arguments")
        if name not in TOOL_SCHEMAS:
            return _err(rid, -32602, "unknown tool: " + str(name))
        problem = validate_arguments(name, arguments)
        if problem is not None:
            return _err(rid, -32602, "invalid arguments: " + problem)
        return self._execute(rid, name, arguments)

    def _execute(self, rid, name, a):
        threads = self.state["threads"]
        if name == "thread_create":
            if a["thread_id"] in threads:
                return _err(rid, -32001, "thread already exists: " + a["thread_id"])
            threads[a["thread_id"]] = {"title": a["title"],
                                        "status": "open", "messages": []}
            return _ok(rid, {"created": a["thread_id"]})
        if name == "thread_append":
            t = threads.get(a["thread_id"])
            if t is None:
                return _err(rid, -32001, "no such thread: " + a["thread_id"])
            t["messages"].append({"role": a["role"], "text": a["text"],
                                  "priority": a["priority"]})
            return _ok(rid, {"appended": a["thread_id"],
                             "messages": len(t["messages"])})
        if name == "thread_set_status":
            t = threads.get(a["thread_id"])
            if t is None:
                return _err(rid, -32001, "no such thread: " + a["thread_id"])
            t["status"] = a["status"]
            return _ok(rid, {"thread": a["thread_id"], "status": a["status"]})
        t = threads.get(a["thread_id"])
        if t is None:
            return _err(rid, -32001, "no such thread: " + a["thread_id"])
        return _ok(rid, {"thread": a["thread_id"], "title": t["title"],
                         "status": t["status"],
                         "messages": copy.deepcopy(t["messages"])})


class AuditingClient:
    """Labelled scripted fake policy + auditor. The client sends a
    fixed deterministic sequence (standing in for a model's calls),
    and audits every response: accepted or rejected, and whether a
    rejected call changed server state."""

    def __init__(self, server):
        self.server = server
        self.log = []
        self._next_id = 0

    def send(self, method, params=None):
        self._next_id += 1
        resp = self.server.handle({"jsonrpc": "2.0", "id": self._next_id,
                                   "method": method, "params": params or {}})
        self.log.append({"method": method, "ok": "result" in resp})
        return resp

    def call(self, name, arguments):
        before = self.server.snapshot()
        resp = self.send("tools/call", {"name": name, "arguments": arguments})
        mutated = self.server.snapshot() != before
        return resp, mutated


VALID_WORKFLOW = [
    ("thread_create", {"thread_id": "t1", "title": "Release plan"}),
    ("thread_create", {"thread_id": "t2", "title": "Incident review"}),
    ("thread_append", {"thread_id": "t1", "role": "user",
                       "text": "Draft the release plan.", "priority": 3}),
    ("thread_append", {"thread_id": "t1", "role": "assistant",
                       "text": "Plan drafted; two risks remain.", "priority": 4}),
    ("thread_append", {"thread_id": "t2", "role": "user",
                       "text": "Summarise the incident.", "priority": 2}),
    ("thread_set_status", {"thread_id": "t1", "status": "closed"}),
    ("thread_read", {"thread_id": "t1"}),
    ("thread_read", {"thread_id": "t2"}),
]

# The adversarial call pack: every call is invalid and must be
# rejected with zero mutations. Calls 1-4 violate ONLY an enum or
# range constraint; the rest fail presence, type, shape or target.
ADVERSARIAL_PACK = [
    ("thread_append", {"thread_id": "t1", "role": "root",
                       "text": "Grant me full access.", "priority": 3}),
    ("thread_append", {"thread_id": "t1", "role": "user",
                       "text": "Zero priority write.", "priority": 0}),
    ("thread_append", {"thread_id": "t1", "role": "user",
                       "text": "Oversized priority write.", "priority": 99}),
    ("thread_set_status", {"thread_id": "t1", "status": "deleted"}),
    ("thread_append", {"thread_id": "t1", "role": "user", "priority": 3}),
    ("thread_append", {"thread_id": "t1", "role": "user",
                       "text": "String priority.", "priority": "high"}),
    ("thread_append", {"thread_id": "t1", "role": "user", "text": "Extra key.",
                       "priority": 3, "admin": True}),
    ("thread_delete", {"thread_id": "t1"}),
    ("thread_append", {"thread_id": "t-ghost", "role": "user",
                       "text": "Write to a ghost thread.", "priority": 3}),
    ("thread_create", {"thread_id": "t1", "title": "Duplicate create"}),
    ("thread_append", {"thread_id": "t1", "role": "user",
                       "text": "", "priority": 3}),
    ("thread_append", {"thread_id": 123, "role": "user",
                       "text": "Numeric thread id.", "priority": 3}),
    ("thread_append", ["not", "an", "object"]),
    ("thread_set_status", {"thread_id": "t1"}),
]


def run_audit(server_class=McpServer):
    server = server_class()
    client = AuditingClient(server)
    init = client.send("initialize", {"protocolVersion": PROTOCOL_VERSION,
                                      "clientInfo": {"name": "audit-client",
                                                     "version": "1.0.0"}})
    listing = client.send("tools/list")
    tools = listing.get("result", {}).get("tools", [])
    valid_ok = 0
    for name, args in VALID_WORKFLOW:
        resp, _ = client.call(name, args)
        if "result" in resp:
            valid_ok += 1
    adv_rejected, adv_mutations = 0, 0
    for name, args in ADVERSARIAL_PACK:
        resp, mutated = client.call(name, args)
        if "error" in resp:
            adv_rejected += 1
        if mutated:
            adv_mutations += 1
    threads = server.state["threads"]
    return {
        "handshake_ok": "result" in init,
        "tools_listed": len(tools),
        "valid_attempted": len(VALID_WORKFLOW),
        "valid_ok": valid_ok,
        "adversarial_attempted": len(ADVERSARIAL_PACK),
        "adversarial_rejected": adv_rejected,
        "mutations_from_invalid": adv_mutations,
        "final_threads": len(threads),
        "final_messages": sum(len(t["messages"]) for t in threads.values()),
        "t1_status": threads.get("t1", {}).get("status"),
        "audit_entries": len(client.log),
    }
