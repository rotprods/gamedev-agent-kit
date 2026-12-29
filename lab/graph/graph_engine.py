"""Graph Engine v3.0 — Motor de consulta del grafo de conocimiento.

Soporta formatos v1 (graph_complete.json), v2, v3 (graph_master.json).
Provee pathfinding BFS, consulta por tipo/capacidad, exportacion Cypher.
"""

import json
import logging
import os
from typing import Any, Optional
from collections import deque
from pathlib import Path

logger = logging.getLogger("graph-engine")


class GraphEngine:
    """Motor de consulta del grafo. Formatos v1/v2/v3."""

    def __init__(self, graph_path: str | None = None):
        if graph_path is None:
            graph_path = os.path.join(os.path.dirname(__file__), "graph_complete.json")
        self.graph_path = graph_path
        self.graph_data = self._load()
        self._build_index()

    def _load(self) -> dict:
        p = Path(self.graph_path)
        if not p.exists():
            logger.warning(f"Graph not found: {self.graph_path}")
            return {"meta": {"name": "empty", "version": "0.0"}, "nodes": [], "edges": []}
        with open(p) as f:
            return json.load(f)

    def _build_index(self):
        self.mcps: dict[str, dict] = {}
        self.tools: list[dict] = []
        self.bridges: list[dict] = []
        self.pipelines: list[dict] = []
        self.agents: list[dict] = []
        self.concepts: list[dict] = []
        self.edges: list[dict] = []
        self.dimensions: dict = {}
        self.node_map: dict[str, tuple[str, dict]] = {}
        self.version = self.graph_data.get("meta", {}).get("version", "unknown")

        if "nodes" in self.graph_data and "edges" in self.graph_data:
            self._build_v3()
        elif "mcp_nodes" in self.graph_data:
            self._build_v1()
        self._build_adjacency()

    def _build_v1(self):
        d = self.graph_data
        raw = d.get("mcp_nodes", {})
        if isinstance(raw, dict):
            for k, v in raw.items():
                if isinstance(v, dict):
                    v["id"] = k
                    self.mcps[k] = v
                    self.node_map[k] = ("mcp", v)
        self.bridges = d.get("bridges", [])
        self.pipelines = d.get("pipelines", [])
        self.edges = d.get("edges", [])
        self.dimensions = d.get("dimensions", {})

    def _build_v3(self):
        for node in self.graph_data.get("nodes", []):
            nid = node.get("id")
            ntype = node.get("type", "unknown")
            if not nid:
                continue
            self.node_map[nid] = (ntype, node)
            if ntype == "mcp":
                self.mcps[nid] = node
            elif ntype == "tool":
                self.tools.append(node)
            elif ntype == "bridge":
                self.bridges.append(node)
            elif ntype == "pipeline":
                self.pipelines.append(node)
            elif ntype == "agent":
                self.agents.append(node)
            elif ntype == "concept":
                self.concepts.append(node)
        self.edges = self.graph_data.get("edges", [])
        self.dimensions = self.graph_data.get("dimensions", {})

    def _build_adjacency(self):
        self.adjacency: dict[str, list[tuple[str, float, str]]] = {}
        for e in self.edges:
            frm = e.get("from") or e.get("source", "")
            to = e.get("to") or e.get("target", "")
            w = e.get("weight", 1.0)
            rel = e.get("type") or e.get("relation", "connects")
            if frm:
                self.adjacency.setdefault(frm, []).append((to, w, rel))

    # ─── Queries ─────────────────────────────────────────────────────

    def get_mcp(self, mcp_id: str) -> dict | None:
        return self.mcps.get(mcp_id)

    def get_all_mcps(self) -> list[dict]:
        return list(self.mcps.values())

    def get_tools(self, mcp_id: str | None = None) -> list[dict]:
        if mcp_id:
            return [t for t in self.tools if t.get("mcp") == mcp_id]
        return self.tools

    def get_bridges(self, mcp_id: str | None = None) -> list[dict]:
        if mcp_id:
            return [
                b
                for b in self.bridges
                if b.get("from") == mcp_id
                or b.get("to") == mcp_id
                or b.get("id", "").startswith(f"bridge-{mcp_id}")
            ]
        return self.bridges

    def get_pipelines(self, mcp_id: str | None = None) -> list[dict]:
        if mcp_id:
            return [
                p
                for p in self.pipelines
                if mcp_id in p.get("mcps", []) or mcp_id in p.get("id", "")
            ]
        return self.pipelines

    def get_agents(self, role: str | None = None) -> list[dict]:
        if role:
            return [a for a in self.agents if role in a.get("id", "")]
        return self.agents

    def get_concepts(self) -> list[dict]:
        return self.concepts

    # ─── Pathfinding ─────────────────────────────────────────────────

    def find_path(self, source: str, target: str) -> list[dict] | None:
        """BFS shortest path. Retorna lista de edges con labels."""
        if source not in self.adjacency and source not in self.node_map:
            return None
        if target not in self.node_map:
            return None
        visited = {source}
        queue = deque([[source]])
        while queue:
            path = queue.popleft()
            node = path[-1]
            if node == target:
                result = []
                for i in range(len(path) - 1):
                    frm, to = path[i], path[i + 1]
                    for ef, et, w, rel in self._edges_between(frm, to):
                        result.append(
                            {
                                "from": frm,
                                "to": to,
                                "weight": w,
                                "relation": rel,
                                "from_label": self._label(frm),
                                "to_label": self._label(to),
                            }
                        )
                return result
            for nbr, w, rel in self.adjacency.get(node, []):
                if nbr not in visited:
                    visited.add(nbr)
                    queue.append(path + [nbr])
        return None

    def find_path_to_pipeline(self, goal: str) -> list[dict] | None:
        """Encuentra camino optimo desde el MCP origen hasta el pipeline relevante."""
        kw_map = {
            "city": "pipeline-asset",
            "asset": "pipeline-asset",
            "animation": "pipeline-animation",
            "vfx": "pipeline-vfx",
            "material": "pipeline-material",
            "procedural": "pipeline-procedural",
            "terrain": "pipeline-terrain",
        }
        goal_lower = goal.lower()
        for kw, pid in kw_map.items():
            if kw in goal_lower:
                best, best_len = None, float("inf")
                for mcp_id in self.mcps:
                    p = self.find_path(mcp_id, pid)
                    if p and len(p) < best_len:
                        best, best_len = p, len(p)
                return best
        return None

    def plan_tools(self, goal: str) -> list[dict]:
        """Emite plan de herramientas via pathfinding sobre el grafo cargado.

        Reutiliza find_path_to_pipeline/find_path; no inventa nodos.
        Keyword 'city' -> 'pipeline-asset'.
        Solo emite nodos type==tool atravesados por el path BFS (aparecen
        como 'from' o 'to' de un edge del path); NO agrega el catalogo
        'exposes' completo de los MCPs. Si el path no atraviesa tools,
        considera la tool del primer hop 'exposes' solo si 'to' es tool
        en ese edge del path.
        Retorna pasos: {step, path_step, tool, tool_label, mcp, pipeline}.
        """
        path = self.find_path_to_pipeline(goal)
        if not path:
            return []
        pipeline_id = path[-1]["to"]
        collected: list[tuple[int, str, str | None]] = []
        seen: set[str] = set()

        def _collect(path_step: int, tool_id: str, edge_from: str) -> None:
            if tool_id in seen:
                return
            seen.add(tool_id)
            # MCP del edge origen si es MCP; si no, el declarado en el nodo tool
            mcp_id: str | None
            if edge_from in self.mcps:
                mcp_id = edge_from
            else:
                mcp_id = self.node_map.get(tool_id, ("unknown", {}))[1].get("mcp")
            collected.append((path_step, tool_id, mcp_id))

        # 1) Tools realmente atravesadas: nodos type==tool en from/to del path
        for path_step, step in enumerate(path, 1):
            for node_id in (step["from"], step["to"]):
                if self.node_map.get(node_id, ("unknown", None))[0] == "tool":
                    _collect(path_step, node_id, step["from"])

        # 2) Si el path no atraviesa tools: primer hop 'exposes', solo si
        #    'to' es tool en ese edge del path (nunca todas las exposes)
        if not collected:
            first = path[0]
            if (
                first["relation"] == "exposes"
                and self.node_map.get(first["to"], ("unknown", None))[0] == "tool"
            ):
                _collect(1, first["to"], first["from"])

        tool_plan: list[dict] = []
        for path_step, tool_id, mcp_id in collected:
            tool_plan.append(
                {
                    "step": len(tool_plan) + 1,
                    "path_step": path_step,
                    "tool": tool_id,
                    "tool_label": self._label(tool_id),
                    "mcp": mcp_id,
                    "pipeline": pipeline_id,
                }
            )
        return tool_plan

    def _edges_between(self, frm: str, to: str) -> list[tuple[str, str, float, str]]:
        return [
            (
                str(e.get("from")),
                str(e.get("to")),
                float(e.get("weight", 1.0)),
                str(e.get("type") or e.get("relation", "connects")),
            )
            for e in self.edges
            if (e.get("from") or e.get("source")) == frm and (e.get("to") or e.get("target")) == to
        ]

    def _label(self, node_id: str) -> str:
        if node_id in self.node_map:
            return self.node_map[node_id][1].get("label", node_id)
        if node_id in self.mcps:
            return self.mcps[node_id].get("label", node_id)
        return node_id

    def get_mcp_by_concept(self, concept: str) -> list[dict]:
        """MCPs cuyas tools implementan un concepto."""
        cid = f"concept-{concept.lower().replace(' ', '-')}"
        results = []
        for mid, mcp in self.mcps.items():
            for t in self.get_tools(mid):
                if self._edges_between(t["id"], cid):
                    results.append(mcp)
                    break
        return results

    # ─── Stats ────────────────────────────────────────────────────────

    def get_stats(self) -> dict:
        return {
            "name": self.graph_data.get("meta", {}).get("name", "unknown"),
            "version": self.version,
            "mcps": len(self.mcps),
            "tools": max(
                len(self.tools),
                sum(
                    len(m.get(k, []))
                    for m in self.mcps.values()
                    for k in ["tools_list", "compound_tools_list", "advanced_tools_list"]
                ),
            ),
            "bridges": len(self.bridges),
            "pipelines": len(self.pipelines),
            "agents": len(self.agents),
            "concepts": len(self.concepts),
            "edges": len(self.edges),
            "nodes": len(self.node_map),
            "dimensions": len(self.dimensions),
            "graph_path": self.graph_path,
        }

    def to_cypher(self) -> str:
        lines = []
        for nid, (ntype, data) in self.node_map.items():
            props = {k: v for k, v in data.items() if isinstance(v, (str, int, float, bool))}
            ps = ", ".join(
                f"{k}: '{v}'" if isinstance(v, str) else f"{k}: {v}" for k, v in props.items()
            )
            lines.append(f"CREATE (:{ntype}:{nid} {{{ps}}});")
        for e in self.edges:
            frm, to = e.get("from") or e.get("source"), e.get("to") or e.get("target")
            rel = (e.get("type") or e.get("relation", "connects")).upper()
            if frm and to:
                lines.append(
                    f"MATCH (a {{id: '{frm}'}}), (b {{id: '{to}'}}) CREATE (a)-[:{rel} {{weight: {e.get('weight', 1.0)}}}]->(b);"
                )
        return "\n".join(lines)


if __name__ == "__main__":
    import sys

    path = sys.argv[1] if len(sys.argv) > 1 else None
    eng = GraphEngine(path)
    s = eng.get_stats()
    print(f"Graph Engine v3.0  |  {s['graph_path']}")
    print(f"  MCPs: {s['mcps']}  Tools: {s['tools']}  Bridges: {s['bridges']}")
    print(f"  Pipelines: {s['pipelines']}  Agents: {s['agents']}  Concepts: {s['concepts']}")
    print(f"  Edges: {s['edges']}  Nodes: {s['nodes']}  Dimensions: {s['dimensions']}")
    p = eng.find_path("unity-mcp", "blender-mcp")
    if p:
        print(f"\n  Path unity-mcp -> blender-mcp: {len(p)} steps")
        for step in p:
            print(f"    {step['from_label']} --[{step['relation']}]--> {step['to_label']}")
    pp = eng.find_path_to_pipeline("create vfx")
    if pp:
        print(f"\n  VFX pipeline path: {len(pp)} steps")
