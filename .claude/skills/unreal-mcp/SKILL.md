---
name: unreal-mcp
description: Use when controlling Unreal Engine 5 through the local flopperam UnrealMCP server (create_blueprint, get_actors_in_level), or when Unreal tools such as bp_create or scene_query are documented but not available.
---

# Unreal MCP (local server)

Three different servers are easy to mix up. Look at your tool list to see which one you have:

| You see | Server | Guide |
|---|---|---|
| `create_blueprint`, `get_actors_in_level` | local, in `upstream/mcp-unreal/Python` | this page |
| `bp_create`, `scene_query` | hosted by Flopperam, needs an account | `upstream/mcp-unreal/skills/` |
| neither, and the port is 8000 | Epic's own plugin | `templates/TPL_T2_unreal_usd/EPIC_MCP_SOP.md` |

The skills in `upstream/mcp-unreal/skills/` describe the hosted server. Their tool names fail on the local one.

## Which tool

| Need | Tool |
|---|---|
| Look at the level | `get_actors_in_level`, `find_actors_by_name` |
| Move or delete | `set_actor_transform`, `delete_actor` |
| Make a Blueprint | `create_blueprint`, `add_component_to_blueprint`, `set_static_mesh_properties`, `set_physics_properties`, `compile_blueprint` |
| Edit a graph | `add_event_node`, `add_node`, `connect_nodes`, `set_node_property`, `create_variable`, `create_function` |
| Read a Blueprint | `read_blueprint_content`, `analyze_blueprint_graph` |
| Materials | `get_available_materials`, `apply_material_to_actor`, `set_mesh_material_color` |
| Block out a level | `create_wall`, `create_staircase`, `create_tower`, `construct_house`, `create_town`, `create_maze` |

## Order of work

1. `get_actors_in_level`.
2. Create the Blueprint, add components, then set their properties.
3. `analyze_blueprint_graph` to get real node and pin names before `connect_nodes`.
4. `compile_blueprint` after each group of changes. Nothing works until it compiles.
5. Look at the actors again. Ask the user to check the viewport: there is no screenshot tool.

## A physics crate

1. `create_blueprint` with `name` and `parent_class` "Actor".
2. `add_component_to_blueprint` with `component_type` "StaticMeshComponent".
3. `set_static_mesh_properties`. `static_mesh` is an asset path. Without your own mesh, use
   "/Engine/BasicShapes/Cube.Cube" and change it later.
4. `set_physics_properties` with `simulate_physics` and `mass`, in kilograms.
5. `compile_blueprint`.

To put one in the level without a Blueprint of your own, use `spawn_physics_blueprint_actor`.

## Not possible with this server

Importing files, landscapes, Niagara, Sequencer, rendering, saving. Say so and give the user the steps
to do it by hand. Remind them to save the level.

To import a mesh by hand: in the Content Browser open the target folder, choose Import, pick the `.fbx`,
keep the import scale at 1, and save. Then right-click the asset and choose Copy Reference to get the path for
`set_static_mesh_properties`.

## Common mistakes

| Symptom | Cause |
|---|---|
| Objects 100 times too small | Unreal works in centimetres |
| Objects lying on their side | Z is up, and the plane is X and Y |
| Thousands of actors in the level | the building tools spawn one actor per cube. Start small |
