# img2threejs — Audit & Integration

> Notes from a reading of the pinned source, not a certification. The full list of tools, with file and
> line, is in [the tool registry](../../TOOL_REGISTRY.md).

## Overview
**Repo**: [img2threejs/img2threejs](https://github.com/img2threejs/img2threejs) v2.6.1
**Purpose**: Rebuild the object in a reference image as a code-only, procedural Three.js model
**Type**: LLM Agent Pipeline (not MCP server)
**Language**: Python (forge pipeline) + TypeScript (output)
**License**: Apache 2.0

## Forge stages

| Stage | For | Scripts that you can run |
|---|---|---|
| stage0_route | choose the way to work | 1 |
| stage1_intake | look at the reference: camera, light, landmarks, materials | 19 |
| stage2_spec | write the specification | 6 |
| stage3_build | write and refine the Three.js code | 10 |
| stage4_review | compare renders with the reference, and the gates | 31 |
| stage5_rig | skeleton, weights and animation | 8 |
| stage6_compose | put several models together | 1 |

`python3 forge/next.py <spec>` says which one comes next. Since version 2 the
CS2 weapons and other subjects are separate plugins, which these scripts do not need.

## Output Format
`THREE.Group` factory in TypeScript with:
- Runtime hierarchy (pivots, sockets, colliders)
- Animation-ready structure
- Procedural shaders
- Generated geometry
