# Queries

## Python

```python
from graph.graph_engine import GraphEngine

engine = GraphEngine("lab/graph/graph_master.json")
engine.get_stats()
engine.find_path("houdini-mcp", "unity-mcp")
engine.plan_tools("export a mesh")
```

## jq

Which project has a tool, and where:

```bash
jq -r '.mcps | to_entries[] | .key as $m | .value.tools[] | select(.name | test("import"))
  | "\($m)  \(.name)  \(.source)"' docs/tool_registry.json
```

Bridges by status:

```bash
jq -r '.bridges | group_by(.status)[] | "\(.[0].status): \(map(.id) | join(", "))"' lab/graph/graph_complete.json
```

Pipelines that use Blender:

```bash
jq -r '.pipelines[] | select(.mcps | index("blender-mcp")) | .name' lab/graph/graph_complete.json
```

## Cypher

`GraphEngine` can write the master graph as Cypher for Neo4j or another database that reads it:

```cypher
MATCH (a {id: "unity-mcp"})-[:exposes]->(t)-[:implements]->(c {id: "concept-material"})
RETURN t.id, t.source_tool
```
