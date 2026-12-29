# img2threejs to Unreal

**Status: notes only, no code.**

1. Export the `THREE.Group` to `.glb` with Three.js `GLTFExporter`.
2. Import the file by hand in the editor. The local Unreal server has no import tool.
3. Use the mesh with `set_static_mesh_properties`.
