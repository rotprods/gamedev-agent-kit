"""The knowledge graph of the skill search-game-knowledge, and its search."""

import copy
import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / ".claude/skills/search-game-knowledge"
spec = importlib.util.spec_from_file_location("knowledge", SKILL / "scripts/knowledge.py")
kb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(kb)

PLASTIC = {
    "id": "symptom:looks-plastic",
    "type": "symptom",
    "label": "Looks plastic",
    "summary": "Every surface shines in the same uniform way.",
    "aliases": ["parece plástico"],
    "evidence": "read",
}
ROUGH = {
    "id": "technique:roughness-map",
    "type": "technique",
    "label": "Roughness map",
    "summary": "An image that says how matt each point is.",
    "evidence": "measured",
}
TOPIC = {
    "topic": "light",
    "guide": "make-it-look-real.md",
    "nodes": [PLASTIC, ROUGH],
    "edges": [
        {"from": ROUGH["id"], "to": PLASTIC["id"], "rel": "fixes", "why": "It breaks the shine."}
    ],
}


def test_a_good_topic_has_no_problems():
    assert kb.problems(TOPIC) == []


@pytest.mark.parametrize(
    ("change", "said"),
    [
        (lambda t: t["edges"][0].update(to="symptom:gone"), "unknown node"),
        (lambda t: t["edges"][0].update(rel="helps"), "unknown relation"),
        (lambda t: t["nodes"].append(dict(PLASTIC)), "twice"),
        (lambda t: t["nodes"][0].update(alias=["x"]), "unknown field"),
        (lambda t: t.pop("edges"), "no list of edges"),
        (lambda t: t["nodes"][0].update(evidence="sure"), "evidence"),
        (lambda t: t["nodes"][0].update(id="tool:looks-plastic"), "type"),
        (lambda t: t["nodes"][0].update(summary="short"), "summary"),
        (lambda t: t.update(guide="no-such-guide.md"), "guide"),
    ],
)
def test_each_mistake_is_found(change, said):
    topic = copy.deepcopy(TOPIC)
    change(topic)
    assert any(said in p for p in kb.problems(topic)), kb.problems(topic)


def test_search_works_in_spanish_and_gives_the_fix():
    graph = kb.merge([TOPIC])
    for words in ("looks plastic", "parece de plastico", "PLÁSTICO"):
        best = kb.search(graph, words)[0]
        assert best["id"] == PLASTIC["id"], words
        assert best["relations"] == [
            "technique:roughness-map fixes symptom:looks-plastic: It breaks the shine."
        ]
    assert kb.search(graph, "zebra") == []


def test_the_same_node_in_two_topics_is_one():
    other = copy.deepcopy(TOPIC) | {"topic": "wear", "guide": "geometry-checks.md"}
    other["nodes"][0]["evidence"] = "measured"
    graph = kb.merge([TOPIC, other])
    assert len(graph["nodes"]) == 2
    assert len(graph["edges"]) == 1
    node = graph["nodes"][PLASTIC["id"]]
    assert node["evidence"] == "measured"  # the best that somebody has
    assert node["guides"] == ["make-it-look-real.md", "geometry-checks.md"]


def test_the_topics_of_the_kit_are_good_and_the_page_is_up_to_date():
    topics = kb.load()
    assert topics
    for topic in topics:
        assert kb.problems(topic) == [], topic["topic"]
    page = (ROOT / "docs/knowledge.md").read_text(encoding="utf-8")
    assert page == kb.page(kb.merge(topics)), "run knowledge.py page docs/knowledge.md"


def test_the_skills_that_the_graph_names_exist():
    have = {p.parent.name for p in ROOT.glob("**/skills/*/SKILL.md") if "upstream" not in p.parts}
    for node in kb.merge(kb.load())["nodes"]:
        if node.startswith("skill:"):
            assert node.split(":")[1] in have, node
