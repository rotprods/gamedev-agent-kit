# Animation pipeline: Blender to Unity or Unreal

```mermaid
graph LR
    Blender -->|.fbx with actions| Unity
    Blender -->|.fbx with actions| Unreal
```

## Steps

| Step | Tool | MCP server |
|---|---|---|
| 1. Rig and animate | `execute_blender_code` | Blender |
| 2. Export `.fbx` with armature and actions | `execute_blender_code` | Blender |
| 3a. Import in Unity with `animation_type` set to `generic` or `humanoid` | `import_model_file` | Unity (CoplayDev) |
| 4a. Build the Animator | `manage_animation` | Unity (CoplayDev) |
| 3b. Import in Unreal | by hand | Unreal |
| 4b. Inspect the Blueprint that plays it | `read_blueprint_content` | Unreal |

`import_model_file` ignores `animation_type` for `.glb`, so use `.fbx` for rigs.
