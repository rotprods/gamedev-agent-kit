#!/usr/bin/env python3
"""Graph Validator v3.0 — Verifica integridad de grafos en formato v3.0 y v2.0.

Valida:
- Nodos unicos y consistentes
- Edges sin referencias colgantes
- Pesos en rango [0,1]
- Bridges con referencias validas
- Pipelines con MCPs existentes
- Dimensiones cubiertas
- Metadata consistente
"""

import json
import sys
from pathlib import Path


def validate_graph(path: str, verbose: bool = False) -> bool:
    errors: list[str] = []
    warnings: list[str] = []

    with open(path) as f:
        graph = json.load(f)

    meta = graph.get("meta", {})
    version = meta.get("version", "unknown")

    is_v3 = "mcp_nodes" in graph
    is_v2 = "nodes" in graph and not is_v3

    if is_v3:
        # Handle both list and dict formats
        if isinstance(graph.get("mcp_nodes"), dict):
            # dict format: {"id": {...}} -> add id from key
            mcp_nodes = []
            for key, val in graph["mcp_nodes"].items():
                if isinstance(val, dict):
                    val["id"] = key
                    mcp_nodes.append(val)
                else:
                    mcp_nodes.append({"id": key, "value": val})
        else:
            mcp_nodes = graph.get("mcp_nodes", [])
        return _validate_v3(graph, meta, mcp_nodes, path, verbose)
    elif is_v2:
        return _validate_v2(graph, meta, path, verbose)
    else:
        errors.append("Unknown graph format (expected v2.0 nodes[] or v3.0 mcp_nodes[])")
        return _report(errors, warnings, path, verbose)


def _validate_v3(graph, meta, mcp_nodes, path, verbose):
    errors = []
    warnings = []

    dims = graph.get("dimensions", {})
    bridges = graph.get("bridges", [])
    pipelines = graph.get("pipelines", [])
    edges = graph.get("edges", [])

    # Check MCP nodes
    mcp_ids = set()
    for node in mcp_nodes:
        nid = node.get("id")
        if not nid:
            errors.append("MCP node missing 'id'")
            continue
        if nid in mcp_ids:
            errors.append(f"Duplicate MCP id: {nid}")
        mcp_ids.add(nid)
        # Check dimensions
        dims_node = node.get("dimensions", {})
        for d in ["D1", "D6", "D20"]:
            if d not in dims_node:
                warnings.append(f"{nid}: missing dimension {d}")

    if verbose:
        print(f"  MCP nodes: {len(mcp_nodes)} valid, {len(mcp_ids)} unique")

    # Check bridges
    for i, bridge in enumerate(bridges):
        bf = bridge.get("from")
        bt = bridge.get("to")
        if bf not in mcp_ids and bf != "hub":
            errors.append(f"Bridge {i}: source '{bf}' not found in MCP nodes")
        if bt not in mcp_ids and bt != "hub":
            errors.append(f"Bridge {i}: target '{bt}' not found in MCP nodes")
        weight = bridge.get("weight", 0)
        if not (0 <= weight <= 10):
            errors.append(f"Bridge {i}: weight {weight} out of range [0,10]")

    if verbose:
        print(
            f"  Bridges: {len(bridges)} total, {sum(1 for b in bridges if b.get('status') == 'works')} working"
        )

    # Check pipelines
    for i, pipe in enumerate(pipelines):
        for mcp_ref in pipe.get("mcps", []):
            if mcp_ref not in mcp_ids:
                errors.append(f"Pipeline {i}: MCP '{mcp_ref}' not found")

    if verbose:
        print(f"  Pipelines: {len(pipelines)} total")

    # Check edges
    for i, edge in enumerate(edges):
        ef = edge.get("from")
        et = edge.get("to")
        if ef not in mcp_ids and ef != "mcp-hub":
            errors.append(f"Edge {i}: source '{ef}' not found")
        if et not in mcp_ids and et not in [p.get("id") for p in pipelines] and et != "mcp-hub":
            errors.append(f"Edge {i}: target '{et}' not found")
        w = edge.get("weight", 0)
        if not (0.0 <= w <= 1.0):
            errors.append(f"Edge {i}: weight {w} out of range [0,1]")

    if verbose:
        print(f"  Edges: {len(edges)} total")

    # Check dimensions
    expected_dims = 24
    actual_dims = len(dims)
    if actual_dims != expected_dims:
        warnings.append(f"Dimension count: expected {expected_dims}, got {actual_dims}")

    return _report(errors, warnings, path, verbose)


def _validate_v2(graph, meta, path, verbose):
    errors = []
    warnings = []

    nodes = graph.get("nodes", [])
    edges = graph.get("edges", [])

    declared_nodes = meta.get("total_nodes", 0)
    declared_edges = meta.get("total_edges", 0)

    if len(nodes) != declared_nodes:
        warnings.append(f"Node count mismatch: declared={declared_nodes}, actual={len(nodes)}")

    if len(edges) != declared_edges:
        warnings.append(f"Edge count mismatch: declared={declared_edges}, actual={len(edges)}")

    node_ids = set()
    for node in nodes:
        nid = node.get("id")
        if not nid:
            errors.append("Node missing 'id'")
            continue
        if nid in node_ids:
            errors.append(f"Duplicate node id: {nid}")
        node_ids.add(nid)

    for i, edge in enumerate(edges):
        frm = edge.get("from")
        to = edge.get("to")
        if frm not in node_ids:
            errors.append(f"Edge {i}: source '{frm}' not found")
        if to not in node_ids:
            errors.append(f"Edge {i}: target '{to}' not found")
        weight = edge.get("weight", 1.0)
        if not (0.0 <= weight <= 1.0):
            errors.append(f"Edge {i}: weight {weight} out of range [0,1]")

    if verbose:
        print(f"  Nodes: {len(nodes)} ({len(node_ids)} unique)")
        print(f"  Edges: {len(edges)}")

    return _report(errors, warnings, path, verbose)


def _report(errors, warnings, path, verbose):
    if errors:
        print(f"\n{'=' * 60}")
        print(f"VALIDATION FAILED: {path}")
        print(f"  Errors: {len(errors)}")
        for e in errors[:10]:
            print(f"  ! {e}")
        if len(errors) > 10:
            print(f"  ... and {len(errors) - 10} more errors")
        print(f"{'=' * 60}")
        return False
    else:
        print(f"\n{'=' * 60}")
        print(f"VALIDATION PASSED: {path}")
        if warnings:
            print(f"  Warnings: {len(warnings)}")
            for w in warnings:
                print(f"  ? {w}")
        if verbose:
            print("  (verbose mode)")
        print(f"{'=' * 60}")
        return True


if __name__ == "__main__":
    verbose = "-v" in sys.argv or "--verbose" in sys.argv
    files = [a for a in sys.argv[1:] if a not in ("-v", "--verbose")]
    if not files:
        files = ["lab/graph/graph_complete.json", "lab/graph/graph_master.json"]

    all_pass = True
    for f in files:
        p = Path(f)
        if not p.exists():
            print(f"SKIPPED: {f} not found")
            continue
        print(f"\nValidating: {f}")
        success = validate_graph(str(p), verbose)
        all_pass = all_pass and success

    sys.exit(0 if all_pass else 1)
