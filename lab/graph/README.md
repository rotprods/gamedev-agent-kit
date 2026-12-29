# Graph

| File | What it is | Made by |
|---|---|---|
| `tool_registry.json` | every tool of the pinned submodules, with file and line | `scripts/extract_tools.py` |
| `graph_complete.json` | the 8 projects, 19 bridges and 10 pipelines | hand, tool lists from the registry |
| `graph_master.json` | a smaller graph of 4 projects, 51 tools, concepts and formats, for path finding | hand |
| `kg-schema.json` | JSON Schema for the graph | hand |

```python
from graph.graph_engine import GraphEngine

engine = GraphEngine("lab/graph/graph_master.json")
print(engine.find_path("unity-mcp", "blender-mcp"))
```

```bash
python3 lab/graph/VALIDATOR.py lab/graph/graph_complete.json lab/graph/graph_master.json
```

Some node ids in `graph_master.json` are ideas, such as `tool-create_object`. The field `source_tool` has the
real tool to call, in that case `execute_blender_code`.

The scores for quality and the other dimensions are one reviewer's opinion. They are not measured.

See [ONTOLOGY.md](ONTOLOGY.md) for the types and [QUERIES.md](QUERIES.md) for examples.
