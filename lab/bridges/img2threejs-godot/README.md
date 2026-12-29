# img2threejs to Godot

**Status: notes only, no code.**

1. Export the `THREE.Group` to `.glb` with Three.js `GLTFExporter`.
2. Copy it into the project and import it with `godot --headless --path <project> --import`.
3. Instance it from a scene. `lab/bridges/godot-blender/roundtrip.py` writes that scene for you.
