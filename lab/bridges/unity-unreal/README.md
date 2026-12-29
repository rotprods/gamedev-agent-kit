# Unity and Unreal

**Status: partial. The commands listed below work on plain data. Every other command answers `"success": false` with the reason. Nothing here talks to an editor.**

| Command | What it does |
|---|---|
| `translate_script` | Replaces a handful of Unity names with their Unreal equivalents. A reading aid: the output does not compile |

## Concepts

| Unity | Unreal |
|---|---|
| MonoBehaviour | ActorComponent |
| GameObject | Actor |
| Transform | SceneComponent |
| Rigidbody | PrimitiveComponent with physics on |
| Animator | AnimBlueprint and SkeletalMesh |
| Prefab | Blueprint class |
| Scene | Level |
| Input System | Enhanced Input |

## Nearest tools

| Task | Unity (CoplayDev) | Unreal (local) |
|---|---|---|
| Create a gameplay class | `create_script` | `create_blueprint` |
| Physics | `manage_physics` | `set_physics_properties` |
| Move an object | `manage_gameobject` | `set_actor_transform` |
| List the scene | `manage_scene` (`get_hierarchy`) | `get_actors_in_level` |
