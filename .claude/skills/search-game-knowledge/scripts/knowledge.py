#!/usr/bin/env python3
"""Search what this kit knows about making 3D games. Standard library only, no network.

  knowledge.py search "looks plastic"       the best matches and their fixes (--type, -n, --json)
  knowledge.py show technique:impostor         one node with all its relations
  knowledge.py path symptom:x technique:y      the shortest chain between two nodes
  knowledge.py check                           look for mistakes in topics/*.json
  knowledge.py page docs/knowledge.md          write the page with symptoms, causes and fixes

Search in English or in Spanish: many nodes have other names in both.
"""

import argparse
import collections
import json
import math
import re
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
KIT = "https://github.com/rotprods/gamedev-agent-kit/blob/main/"
GUIDES = KIT + "docs/guides/"
SKILL = KIT + ".claude/skills/search-game-knowledge/SKILL.md"
TYPES = {
    "technique": "a way to do something",
    "tool": "a program, library or service",
    "asset": "a model, texture, sound or set of them",
    "workflow": "steps in an order",
    "principle": "a rule to decide with",
    "risk": "what can go wrong before it does",
    "license": "what you may do with something",
    "symptom": "what you see or hear when something is wrong",
    "metric": "what you measure, and its limit",
    "engine": "a game engine or 3D program",
    "skill": "a skill of this kit",
}
# How each relation reads. The order is the order in which a search shows them.
RELATIONS = {
    "fixes": "A makes B go away",
    "causes": "A produces B",
    "requires": "A does not work without B",
    "conflicts_with": "A and B together go wrong",
    "measured_by": "B says if A works",
    "improves": "A makes B better",
    "alternative_to": "A or B, for the same job",
    "precedes": "A goes before B",
    "part_of": "A is one step or piece of B",
    "implements": "A is a program that does B",
    "works_in": "A works in the program B",
    "licensed_under": "A has the licence B",
    "costs": "A spends B",
}
EVIDENCE = {
    "measured": "we have a number of our own",
    "read": "we saw it in the code or the document of the source",
    "computed": "we worked it out from a formula, and did not see it in a game",
    "reported": "its author says so, and we did not check it",
    "idea": "nobody here has tried it",
}
FIELDS = {"id", "type", "label", "summary", "evidence", "tags", "aliases", "url"}
STOP = set(
    "a an the of to in on like is are for and or with my how do i it el la los las un una de del"
    " en es y o con mi como que se por para al no".split()
)


def load(folder=HERE / "topics"):
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(folder.glob("*.json"))]


def problems(topic):
    """Mistakes of one topic, as texts."""
    out, ids = [], set()
    for key in ("nodes", "edges"):
        if not isinstance(topic.get(key), list):
            return [f"no list of {key}"]
    for node in topic["nodes"]:
        name = node.get("id", "")
        if name in ids:
            out.append(f"{name} is there twice")
        ids.add(name)
        for key in sorted(set(node) - FIELDS):
            out.append(f"{name}: unknown field {key}")
        if node.get("type") not in TYPES or not re.fullmatch(node["type"] + ":[a-z0-9-]+", name):
            out.append(f"{name}: the type is wrong, or the id does not start with it")
        if not 30 <= len(node.get("summary", "")) <= 400:
            out.append(f"{name}: the summary needs between 30 and 400 characters")
        if node.get("evidence") not in EVIDENCE:
            out.append(f"{name}: the evidence must be one of {', '.join(EVIDENCE)}")
        if not node.get("label"):
            out.append(f"{name}: no label")
        if not node.get("url", "https://").startswith("https://"):
            out.append(f"{name}: the url must start with https://")
    for edge in topic["edges"]:
        for end in (edge.get("from"), edge.get("to")):
            if end not in ids:
                out.append(f"a relation goes to an unknown node, {end}")
        if edge.get("rel") not in RELATIONS:
            out.append(f"unknown relation {edge.get('rel')}")
    guides = HERE.parents[2] / "docs/guides"
    if guides.is_dir() and not (guides / topic.get("guide", "")).is_file():
        out.append(f"the guide {topic.get('guide')} does not exist")
    return out


def merge(topics):
    """One graph. A node that is in several topics is one node, with the best evidence."""
    nodes, edges = {}, {}
    order = list(EVIDENCE)
    for topic in topics:
        for new in topic["nodes"]:
            node = nodes.setdefault(
                new["id"],
                {"type": new["type"], "label": new["label"], "evidence": new["evidence"]}
                | {k: [] for k in ("summaries", "tags", "aliases", "urls", "guides")},
            )
            node["evidence"] = min(node["evidence"], new["evidence"], key=order.index)
            for key, values in (
                ("summaries", [new["summary"]]),
                ("tags", new.get("tags", [])),
                ("aliases", new.get("aliases", [])),
                ("urls", [new["url"]] if new.get("url") else []),
                ("guides", [topic["guide"]]),
            ):
                node[key] += [v for v in values if v not in node[key]]
        for edge in topic["edges"]:
            edges.setdefault((edge["from"], edge["rel"], edge["to"]), edge.get("why", ""))
    return {"nodes": nodes, "edges": edges}


def words(text):
    text = unicodedata.normalize("NFD", text.lower())
    out = []
    for word in re.findall(r"[a-z0-9]+", "".join(c for c in text if not unicodedata.combining(c))):
        if word in STOP:
            continue
        if len(word) > 4:
            word = re.sub(r"(?<!s)s$", "", word).rstrip("e")
        out.append(word)
    return out


def relations(graph, name):
    """The relations of a node, as texts, the most useful first."""
    order = list(RELATIONS)
    mine = sorted(
        (e for e in graph["edges"] if name in (e[0], e[2])), key=lambda e: order.index(e[1])
    )
    return [" ".join(e) + (f": {graph['edges'][e]}" if graph["edges"][e] else "") for e in mine]


def search(graph, text, count=8, kind=None):
    weights = {}
    for name, node in graph["nodes"].items():
        own = weights[name] = {}
        for weight, texts in (
            (5, [node["label"], name.split(":")[1]]),
            (4, node["aliases"]),
            (2, node["tags"]),
            (1, node["summaries"]),
        ):
            for word in {w for t in texts for w in words(t)}:
                own[word] = max(own.get(word, 0), weight)
    seen_in = collections.Counter(w for own in weights.values() for w in own)
    asked, score = set(words(text)), {}
    for name, own in weights.items():
        hits = [w for w in asked if w in own]
        if not hits or (kind and graph["nodes"][name]["type"] != kind):
            continue
        rare = sum(own[w] * math.log(1 + len(weights) / seen_in[w]) for w in hits)
        score[name] = rare * len(hits) / len(asked)
        node = graph["nodes"][name]
        # Exactly the name of a node, or one of its other names: that node goes first
        if any(set(words(t)) == asked for t in [node["label"], name.split(":")[1]]):
            score[name] *= 3
        elif any(set(words(t)) == asked for t in node["aliases"]):
            score[name] *= 2
    best = sorted(score, key=lambda n: (-score[n], n))[:count]
    return [
        {
            "id": n,
            "share": round(sum(w in weights[n] for w in asked) / len(asked), 2),
            "label": graph["nodes"][n]["label"],
            "summary": graph["nodes"][n]["summaries"][0],
            "evidence": graph["nodes"][n]["evidence"],
            "relations": relations(graph, n)[:6],
            "read": [GUIDES + g for g in graph["nodes"][n]["guides"]],
            "urls": graph["nodes"][n]["urls"],
        }
        for n in best
    ]


def path(graph, start, end):
    near = collections.defaultdict(list)
    for a, rel, b in graph["edges"]:
        near[a].append((b, f"{a} {rel} {b}"))
        near[b].append((a, f"{a} {rel} {b}"))
    chains, todo = {start: []}, collections.deque([start])
    while todo:
        here = todo.popleft()
        if here == end:
            return chains[here]
        for there, step in near[here]:
            if there not in chains:
                chains[there] = [*chains[here], step]
                todo.append(there)
    return None


def page(graph):
    """A page for people: each symptom with its causes and its fixes."""
    nodes, edges = graph["nodes"], graph["edges"]
    count = collections.Counter(n["evidence"] for n in nodes.values())
    kinds = collections.Counter(n["type"] for n in nodes.values())
    lines = [
        "# What you see, why, and what to do",
        "",
        "<!-- Made by knowledge.py, of the skill search-game-knowledge. Do not edit. -->",
        "",
        f"It comes from a graph of {len(nodes)} pieces of knowledge and {len(edges)} relations.",
        "To ask it from your agent, use the skill",
        f"[search-game-knowledge]({SKILL}).",
        "",
        "## How far to trust it",
        "",
        "| Evidence | What it means | Pieces |",
        "|---|---|---|",
        *(f"| {k} | {v} | {count[k]} |" for k, v in EVIDENCE.items()),
        "",
        "## The kinds of pieces",
        "",
        "| Kind | What it is | How many |",
        "|---|---|---|",
        *(f"| {k} | {v} | {kinds[k]} |" for k, v in TYPES.items() if kinds[k]),
        "",
        "## Symptoms",
        "",
        "| You see | Causes | Try | More |",
        "|---|---|---|---|",
    ]

    def cell(names):
        return "<br>".join(f"{nodes[n]['label']} *({nodes[n]['evidence']})*" for n in names) or "—"

    for name, node in sorted(nodes.items(), key=lambda x: x[1]["label"].lower()):
        if node["type"] != "symptom":
            continue
        causes = [a for a, rel, b in sorted(edges) if rel == "causes" and b == name]
        fixes = [a for a, rel, b in sorted(edges) if rel == "fixes" and b == name]
        if not causes and not fixes:
            continue
        more = ", ".join(f"[{g[:-3].replace('-', ' ')}](guides/{g})" for g in node["guides"])
        lines.append(f"| {node['label']} | {cell(causes)} | {cell(fixes)} | {more} |")
    return "\n".join(lines).replace("\\", "") + "\n"


def main():
    p = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    p.add_argument("command", choices=["search", "show", "path", "check", "page"])
    p.add_argument("words", nargs="*")
    p.add_argument("-n", type=int, default=6)
    p.add_argument("--type", choices=sorted(TYPES))
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    topics = load()
    if a.command == "check":
        found = [f"{t['topic']}: {x}" for t in topics for x in problems(t)]
        print("\n".join(found) or f"{len(topics)} topics, 0 problems")
        return 1 if found or not topics else 0
    graph = merge(topics)
    if a.command == "search":
        found = search(graph, " ".join(a.words), a.n, a.type)
        if a.json:
            print(json.dumps(found, ensure_ascii=False, indent=1))
        elif found and all(x["share"] <= 0.5 for x in found):
            print("WEAK: no result has more than half of your words. Try others.\n")
        for x in [] if a.json else found:
            print(f"{x['id']}  ({x['evidence']})\n  {x['summary']}")
            print(
                "".join(f"  - {r}\n" for r in x["relations"]) + f"  read: {', '.join(x['read'])}\n"
            )
        return 0 if found else "nothing found: try other words, or fewer"
    if len(a.words) != {"show": 1, "path": 2, "page": 1}[a.command]:
        p.error("wrong number of words")
    if a.command == "page":
        Path(a.words[0]).write_text(page(graph), encoding="utf-8")
        return 0
    for name in a.words:
        if name not in graph["nodes"]:
            return f"no such node: {name}. Look for it with search"
    if a.command == "show":
        node = graph["nodes"][a.words[0]] | {"relations": relations(graph, a.words[0])}
        print(json.dumps(node, ensure_ascii=False, indent=1))
        return 0
    chain = path(graph, *a.words)
    print("\n".join(chain or []) or "no path")
    return 0 if chain is not None else 1


if __name__ == "__main__":
    sys.exit(main())
