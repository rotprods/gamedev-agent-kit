# 3D reconstruction pipeline: image to model

| Step | Script or tool | Where |
|---|---|---|
| 1. Check the reference image | `probe_image`, `check_reference_admission` | img2threejs |
| 2. List the details | `build_detail_inventory`, `extract_landmarks` | img2threejs |
| 3. Write the spec | `new_sculpt_spec`, `validate_sculpt_spec` | img2threejs |
| 4. Generate and refine the code | `generate_threejs_factory`, `orchestrate_passes` | img2threejs |
| 5. Compare with the reference | `make_comparison_sheet`, `append_review` | img2threejs |
| 6. Export `.glb` | Three.js `GLTFExporter`, in a browser | your page |
| 7. Import | see the `img2threejs-*` bridges | the engine you use |

`python3 forge/next.py <spec>` prints the next step at any time.
