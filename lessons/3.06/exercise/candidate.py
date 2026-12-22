# FOUND candidate for AIE 3.06 -- a GraphRAG build whose entity
# resolver normalises machine codes by stripping a trailing
# letter. Designed defect: AP-7B merges into AP-7, the merged
# node inherits the junior press's procedure P-115 as its own,
# and the questions that name the junior press lose their only
# fact. Everything else is the shipped build, which is exactly
# why the defect demos well: most of the suite still passes.
#
"""GraphRAG lab for the thread agent (AIE 3.06).

Self-contained, standard library only, deterministic. No external
API and no real model is called: question routing is a labelled
scripted fake -- a fixed, deterministic procedure standing in for
a model -- so every number below is reproducible arithmetic, not
a vendor claim.

Two retrieval systems answer the same fixed question suite over
one small original corpus of machine and procedure documents --
the course's own miniature of the Phase 2 corpus, standing beside
the Knowledge Service the thread agent already uses.

  * Vector baseline -- every document is one chunk; a question is
    scored against every chunk by keyword overlap and only the
    top two chunks are kept. That context limit is its honest
    design: fast, simple, and unable to hold evidence that is
    spread over three documents at once. It is also the only one
    of the two that can read the corpus's uncoded notes, because
    it needs no structure at all.
  * GraphRAG -- rule-based extraction pulls coded entities
    (machines, procedures, components) and the relations the
    documents state in words (governs, uses) into a graph.
    Local search starts at the question's named entity and walks
    two hops, gathering the facts on the edges it crosses.
    Global search answers collection-wide questions from
    community reports: one pre-written summary per connected
    community of the graph, never every document in one prompt.

Entity resolution is the graph's honesty anchor. Two machine
codes that share a prefix are two machines. The shipped resolver
keeps every full code distinct; the exercise's found candidate
normalises a code by stripping its trailing letter, merges two
machines into one node, and so attaches one machine's procedure
to the other -- counted here as merge errors, never absorbed.
"""
import re

TOP_K_VECTOR = 2
LOCAL_DEPTH = 2
CODE_RE = re.compile(r"\b(?:[A-Z]{2,3}-\d+[A-Z]?|P-\d+)\b")

# The corpus: doc id -> (fact the doc carries or None, text).
# A fact is the grounded content a correct answer must carry.
# Note documents carry a fact but state no coded relation, so
# extraction builds no edge for them: the graph cannot see them.
DOCS = {
    "d01": ("P-110 governs AP-7",
            "atlas press procedure P-110 daily inspection governs machine AP-7 before every shift"),
    "d02": ("P-120 governs AP-7",
            "atlas press procedure P-120 die change governs machine AP-7 with the die warm"),
    "d03": ("AP-7 uses HYD-7",
            "atlas press machine AP-7 uses hydraulic unit HYD-7 for clamping force"),
    "d04": ("P-140 governs HYD-7",
            "hydraulic service procedure P-140 governs component HYD-7 on a monthly cycle"),
    "d05": ("P-115 governs AP-7B",
            "atlas press junior procedure P-115 governs machine AP-7B junior press only"),
    "d06": ("P-210 governs KL-3",
            "kite lathe procedure P-210 spindle check governs machine KL-3 each morning"),
    "d07": ("P-220 governs KL-3",
            "kite lathe procedure P-220 coolant flush governs machine KL-3 each week"),
    "d08": ("KL-3 uses SP-3",
            "kite lathe machine KL-3 uses spindle unit SP-3 for finishing cuts"),
    "d09": ("P-240 governs SP-3",
            "spindle service procedure P-240 governs component SP-3 on a quarterly cycle"),
    "d10": ("P-310 governs CM-5",
            "cobalt mill procedure P-310 table calibration governs machine CM-5"),
    "d11": ("P-320 governs CM-5",
            "cobalt mill procedure P-320 guard inspection governs machine CM-5"),
    "d12": ("CM-5 uses VAC-5",
            "cobalt mill machine CM-5 uses vacuum unit VAC-5 for chip removal"),
    "d13": ("P-340 governs VAC-5",
            "vacuum service procedure P-340 governs component VAC-5 on a monthly cycle"),
    "d14": (None,
            "night shift note the warm die change on the atlas press takes forty minutes"),
    "d15": (None,
            "operator note the kite lathe coolant smells sweet when the flush is overdue"),
    "d16": (None,
            "stores note spare spindle belts for the kite lathe are kept in cabinet nine"),
    "d17": (None,
            "shift note the cobalt mill guard rattles loudly above speed setting six"),
    "d18": (None,
            "handover note the hydraulic unit weeps a little oil after long runs"),
}

# Facts carried only by the uncoded notes: retrievable as chunk
# text, invisible to the graph. Keyed by doc id.
NOTE_FACTS = {
    "d14": "the warm die change takes forty minutes",
    "d15": "the coolant smells sweet when the flush is overdue",
    "d16": "spare spindle belts are kept in cabinet nine",
    "d17": "the guard rattles above speed setting six",
    "d18": "the hydraulic unit weeps oil after long runs",
}

# The fixed suite: (id, class, question words for vector scoring,
# mode, entry entity, facts a fully grounded answer must carry).
# graph class: evidence spread over three documents, or reached
# only by walking an edge the question never words. vector class:
# the answer lives in one uncoded note. both class: one direct
# governs fact, worded the way its document words it.
QUESTIONS = [
    ("q01", "graph", "which procedures govern the atlas press", "local", "AP-7",
     ["P-110 governs AP-7", "P-120 governs AP-7", "P-140 governs HYD-7"]),
    ("q02", "graph", "which procedures govern the kite lathe", "local", "KL-3",
     ["P-210 governs KL-3", "P-220 governs KL-3", "P-240 governs SP-3"]),
    ("q03", "graph", "which procedures govern the cobalt mill", "local", "CM-5",
     ["P-310 governs CM-5", "P-320 governs CM-5", "P-340 governs VAC-5"]),
    ("q04", "graph", "which procedures govern the junior press", "local", "AP-7B",
     ["P-115 governs AP-7B"]),
    ("q05", "graph", "what kinds of service procedures appear across the plant",
     "global", None,
     ["P-140 governs HYD-7", "P-240 governs SP-3", "P-340 governs VAC-5"]),
    ("q06", "vector", "warm die change takes how many minutes", "note", None,
     ["the warm die change takes forty minutes"]),
    ("q07", "vector", "coolant smells sweet flush overdue", "note", None,
     ["the coolant smells sweet when the flush is overdue"]),
    ("q08", "vector", "spare spindle belts kept cabinet", "note", None,
     ["spare spindle belts are kept in cabinet nine"]),
    ("q09", "vector", "guard rattles above speed setting six", "note", None,
     ["the guard rattles above speed setting six"]),
    ("q10", "vector", "hydraulic unit weeps oil long runs", "note", None,
     ["the hydraulic unit weeps oil after long runs"]),
    ("q11", "both", "procedure P-110 daily inspection governs machine AP-7", "local", "AP-7",
     ["P-110 governs AP-7"]),
    ("q12", "both", "procedure P-210 spindle check governs machine KL-3", "local", "KL-3",
     ["P-210 governs KL-3"]),
    ("q13", "both", "procedure P-310 table calibration governs machine CM-5", "local", "CM-5",
     ["P-310 governs CM-5"]),
    ("q14", "both", "procedure P-115 governs machine AP-7B junior", "local", "AP-7B",
     ["P-115 governs AP-7B"]),
    ("q15", "both", "hydraulic service procedure P-140 governs component HYD-7", "local", "HYD-7",
     ["P-140 governs HYD-7"]),
]


def resolve(code):
    """FOUND resolver: normalises a code by stripping a trailing
    letter, so AP-7B collapses into AP-7. Two machines become
    one node, and the junior press's procedure attaches to the
    senior press -- silently."""
    return re.sub(r"(\d)[A-Z]$", r"\1", code)


def extract(resolver=resolve):
    """Rule-based extraction. A governs sentence links its
    procedure code to the other code in the same document; a
    uses sentence links machine to component. Returns (nodes,
    edges) where each edge is (source, relation, target, fact).
    Merge errors: distinct full codes the resolver collapses."""
    nodes, edges, seen_codes = set(), [], set()
    for doc_id, (fact, text) in DOCS.items():
        codes = CODE_RE.findall(text)
        for c in codes:
            seen_codes.add(c)
            nodes.add(resolver(c))
        if fact is None:
            continue
        if " governs " in text and len(codes) >= 2:
            # The edge's fact is stated from the RESOLVED codes:
            # if resolution merges two machines, the merged
            # machine inherits the other's procedure in the
            # fact itself -- the wrong attachment is the failure.
            edges.append((resolver(codes[0]), "governs", resolver(codes[1]),
                          "%s governs %s" % (resolver(codes[0]),
                                             resolver(codes[1]))))
        elif " uses " in text and len(codes) >= 2:
            edges.append((resolver(codes[0]), "uses", resolver(codes[1]),
                          "%s uses %s" % (resolver(codes[0]),
                                          resolver(codes[1]))))
    merged = len(seen_codes) - len({resolver(c) for c in seen_codes})
    return nodes, edges, merged


def build_graph(resolver=resolve):
    nodes, edges, merged = extract(resolver)
    adj = {n: set() for n in nodes}
    for a, _rel, b, _fact in edges:
        adj[a].add(b)
        adj[b].add(a)
    return {"nodes": nodes, "edges": edges, "adj": adj,
            "merge_errors": merged}


def communities(graph):
    """Connected components of the graph, as community reports:
    one summary per community listing its governs facts."""
    seen, reports = set(), []
    for node in sorted(graph["nodes"]):
        if node in seen:
            continue
        stack, comp = [node], set()
        while stack:
            cur = stack.pop()
            if cur in comp:
                continue
            comp.add(cur)
            stack.extend(graph["adj"][cur] - comp)
        seen |= comp
        facts = sorted({f for a, r, b, f in graph["edges"]
                        if r == "governs" and (a in comp or b in comp)})
        reports.append({"members": sorted(comp), "facts": facts})
    return reports


def _score(question_text, chunk_text):
    q = set(question_text.split())
    return len(q & set(chunk_text.split()))


def _chunks():
    out = []
    for doc_id, (fact, text) in DOCS.items():
        carried = fact if fact is not None else NOTE_FACTS[doc_id]
        out.append((doc_id, carried, text))
    return out


def run_vector():
    """Chunk retrieval: score every chunk, keep the top two.
    Returns (results, tokens) with tokens counted as words of
    the kept chunks plus the question's words, per question."""
    results, tokens = [], 0
    for qid, _cls, qtext, _mode, _entry, facts in QUESTIONS:
        ranked = sorted(_chunks(),
                        key=lambda c: (-_score(qtext, c[2]), c[0]))
        kept = [c for c in ranked if _score(qtext, c[2]) > 0][:TOP_K_VECTOR]
        tokens += len(qtext.split()) + sum(len(c[2].split()) for c in kept)
        found = [f for f in facts if any(c[1] == f for c in kept)]
        results.append({"question_id": qid, "facts_found": found,
                        "facts_required": list(facts),
                        "fully_grounded": found == list(facts)})
    return results, tokens


def run_graph(resolver=resolve):
    """GraphRAG: local search walks two hops from the entry
    entity; global search reads the community reports; a note
    question has no entry entity and no coded edge, so the
    graph finds nothing for it -- the loss is structural.
    Returns (results, tokens, merge_errors). Tokens are counted
    as words of the facts gathered plus the question's words."""
    graph = build_graph(resolver)
    reports = communities(graph)
    edge_facts = {}
    for a, _r, b, f in graph["edges"]:
        edge_facts.setdefault(a, []).append(f)
        edge_facts.setdefault(b, []).append(f)
    results, tokens = [], 0
    for qid, _cls, qtext, mode, entry, facts in QUESTIONS:
        if mode == "local" and entry is not None:
            gathered = local_facts(graph, resolver(entry), edge_facts)
        elif mode == "global":
            gathered = global_facts(reports)
        else:
            gathered = []
        gathered = sorted(set(gathered))
        tokens += len(qtext.split()) + sum(len(f.split()) for f in gathered)
        found = [f for f in facts if f in gathered]
        results.append({"question_id": qid, "facts_found": found,
                        "facts_required": list(facts),
                        "fully_grounded": found == list(facts)})
    return results, tokens, graph["merge_errors"]


def local_facts(graph, start, edge_facts):
    """Local search: walk LOCAL_DEPTH hops from the entry
    entity, gathering the facts on every edge touched."""
    gathered, frontier, visited = [], {start}, {start}
    for _ in range(LOCAL_DEPTH):
        nxt = set()
        for node in frontier:
            gathered.extend(edge_facts.get(node, []))
            nxt |= graph["adj"].get(node, set()) - visited
        visited |= nxt
        frontier = nxt
    for node in frontier:
        gathered.extend(edge_facts.get(node, []))
    return gathered


def global_facts(reports):
    """Global search: read the community reports and gather
    the service-procedure facts they summarise, without putting
    every document into one prompt."""
    gathered = []
    for rep in reports:
        if any("governs HYD" in f or "governs SP" in f
               or "governs VAC" in f for f in rep["facts"]):
            gathered.extend(rep["facts"])
    return gathered


def _class_counts(results):
    out = {}
    for (_qid, cls, *_rest), r in zip(QUESTIONS, results):
        tot, passed = out.get(cls, (0, 0))
        out[cls] = (tot + 1, passed + (1 if r["fully_grounded"] else 0))
    return out


def run_lab(resolver=resolve):
    """Run both systems over the suite and report the split.
    `resolver` lets the harness grade the found candidate's
    resolver through the same lab."""
    vec, v_tokens = run_vector()
    gra, g_tokens, merges = run_graph(resolver)
    graph = build_graph(resolver)
    vc, gc = _class_counts(vec), _class_counts(gra)
    return {
        "questions": len(QUESTIONS),
        "docs": len(DOCS),
        "entities": len(graph["nodes"]),
        "edges": len(graph["edges"]),
        "communities": len(communities(graph)),
        "vector_graph_pass": vc["graph"][1],
        "vector_vector_pass": vc["vector"][1],
        "vector_both_pass": vc["both"][1],
        "graph_graph_pass": gc["graph"][1],
        "graph_vector_pass": gc["vector"][1],
        "graph_both_pass": gc["both"][1],
        "class_size": vc["graph"][0],
        "vector_tokens": v_tokens,
        "graph_tokens": g_tokens,
        "merge_errors": merges,
    }
