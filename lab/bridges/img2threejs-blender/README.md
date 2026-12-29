# img2threejs to Blender

**Status: plan only. The connector builds a list of tool calls as Python dictionaries. It does not send them: your agent has to make the calls.**

`forge_to_blender` turns a spec into calls to `execute_blender_code`, each with a short bpy script:
create the mesh, add modifiers, create and assign materials.

img2threejs writes TypeScript, not a model file. To carry over real geometry, export the
`THREE.Group` with Three.js `GLTFExporter` in a browser, then import that `.glb` in Blender with
`bpy.ops.import_scene.gltf`.
