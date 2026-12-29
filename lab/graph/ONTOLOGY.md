# Types in the graph

## Nodes of `graph_master.json`

| Type | Count | Examples |
|---|---|---|
| tool | 51 | `tool-manage_scene`, with its real name in `source_tool` |
| agent | 17 | `agent-orchestrator`, `agent-unity-builder` |
| concept | 11 | `concept-mesh`, `concept-material` |
| pipeline | 6 | `pipeline-asset` |
| format | 5 | `format-fbx`, `format-gltf` |
| mcp | 4 | `unity-mcp`, `blender-mcp` |
| bridge | 4 | `bridge-unity-blender` |
| domain | 4 | `domain-game-engine` |
| system | 1 | `mcp-hub` |

The agents are roles in a plan. There is no program behind each one.

## Edges

| Type | Reads as |
|---|---|
| manages | the hub manages an MCP |
| exposes | an MCP exposes a tool |
| implements | a tool deals with a concept |
| depends | a tool needs another one first |
| connects | a bridge relates to a tool |
| bridges | a bridge relates to a concept |
| uses | a pipeline uses a bridge |
| produces | a pipeline produces a concept |
| equivalent | two tools do a similar job in different programs |
| orchestrates, delegates, routes | relations between agents, pipelines and bridges |
| transforms | a bridge deals with a file format |

`kg-schema.json` has the full list.

## Dimensions

Each project in `graph_complete.json` has values for D1 to D24. `dimensions` in that file has their names. D6
is the number of tools and comes from the registry. The rest are opinions.
