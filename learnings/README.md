# Learnings

What went wrong while making games and 3D scenes with AI agents, and how not to repeat it.

There are <!-- auto:lesson-count -->107<!-- /auto:lesson-count --> lessons. Each one is a short file about one thing that happened.

| Evidence | What it means |
|---|---|
| measured | we have a number of our own |
| observed | we saw it happen and did not measure it |
| cited | somebody else says it, and there is a link |

## By topic
<!-- auto:lessons -->
### Animation

| Lesson | Programs | Evidence |
|---|---|---|
| [A pose shorter than a frame may never be drawn](animation/latch-short-poses.md) | any real-time engine | measured |
| [Let falling water speed up](animation/let-falling-water-speed-up.md) | Blender 5.3 | measured |
| [Measure how aligned a group of animals is](animation/measure-how-aligned-a-group-is.md) | Python, Blender 5.3 | measured |
| [Send time around a circle to close a loop](animation/send-time-around-a-circle.md) | Blender 5.3 | measured |

### Characters

| Lesson | Programs | Evidence |
|---|---|---|
| [Look at first person arms in the middle of each animation](characters/look-in-the-middle-of-each-animation.md) | Blender 4.5 | observed |
| [Measure how deep a hand goes in, and how much of it](characters/measure-hand-overlap-in-two-ways.md) | Blender 4.5 | measured |

### Checking

| Lesson | Programs | Evidence |
|---|---|---|
| [A count at the end of a pipe can hide a refused command](checking/a-count-can-hide-a-refused-command.md) | Shell, Git | observed |
| [Print every place that a check reports, not only the worst one](checking/a-false-report-can-hide-a-true-one.md) | Blender 5.0, Python 3.11 | measured |
| [An edge score that accepts any near edge can pass a wrong shape](checking/an-edge-score-can-pass-with-no-likeness.md) | Python, Blender | measured |
| [Do not accept a picture because its brightness and contrast are normal](checking/brightness-does-not-say-that-a-picture-can-be-read.md) | Any renderer or engine | measured |
| [Test a viewer by changing its state, not only with still pictures](checking/change-the-state-of-a-viewer-in-its-tests.md) | Three.js, Playwright | measured |
| [Check a guide against its source, not against the notes about it](checking/check-a-guide-against-its-source-not-its-notes.md) | any guide written by agents from other people's code | measured |
| [Check between the angles that a thing was made for](checking/check-between-the-angles-that-a-thing-was-made-for.md) | any 3D program or engine | measured |
| [Check every combination of swappable parts](checking/check-every-combination-of-swappable-parts.md) | Blender 4.5 | measured |
| [Do not trust an image measure until it predicts a new pair](checking/check-that-a-measure-predicts-the-judges.md) | Blender 5.3.1, Python | measured |
| [Compare each version with the photo and with the version before](checking/compare-each-version-with-the-last-one-too.md) | Blender 5.3, AI judges | measured |
| [Do not save a mesh with bad numbers](checking/do-not-save-a-mesh-with-bad-numbers.md) | Python, NumPy, Blender 5.3 | measured |
| [A loop can change its length when you encode it](checking/encoded-loop-changes-length.md) | ffmpeg, any engine | measured |
| [Follow the contacts of each part down to the floor](checking/follow-contacts-down-to-the-floor.md) | Blender 4.5 | measured |
| [Give a visual judge a good copy and five pixels of fault](checking/give-a-judge-a-good-copy.md) | Blender 5.3.1, AI judges | measured |
| [Give each small detail its own camera](checking/give-each-small-detail-its-own-camera.md) | Blender 5.3 | observed |
| [Keep the whole name when you match by name](checking/keep-the-whole-name-when-you-match-by-name.md) | Blender 5.0.1 (module bpy), Python | measured |
| [Look at what the failures have in common before you change a number](checking/look-at-what-the-failures-have-in-common.md) | Blender 5.3, Python | measured |
| [Look at the scene even when every test passes](checking/look-even-when-every-test-passes.md) | Blender 5.3 | observed |
| [Measure a complaint before you fix it](checking/measure-a-complaint-before-you-fix-it.md) | Blender 4.5 | measured |
| [Measure positions in world coordinates, not inside the object](checking/measure-positions-in-world-coordinates.md) | Blender | measured |
| [The same number twice does not prove that the test is right](checking/repeating-a-test-does-not-prove-it.md) | Python | measured |
| [Tested on Linux does not mean tested](checking/run-the-checks-on-each-system.md) | Linux, macOS 26.5 | observed |
| [Say what you are counting](checking/say-what-you-are-counting.md) | Python, JavaScript | measured |
| [Score each opening on its own](checking/score-each-opening-on-its-own.md) | Python | measured |
| [See each check fail once before you trust it](checking/see-each-check-fail-once.md) | C++20, Python | measured |
| [A judge without photos cannot say that it is the wrong place](checking/show-a-judge-photos-of-the-place.md) | Blender 5.3, AI judges | observed |
| [Tell Blender that a property changed before you test it](checking/tell-blender-that-a-property-changed.md) | Blender 5.3 | observed |
| [A grey card hides the colour error of a video](checking/test-colour-with-colours-not-with-grey.md) | ffmpeg | measured |
| [A new check must first pass files that are known to be good](checking/try-a-check-on-files-that-are-known-to-be-good.md) | any checking program | measured |
| [When a tool hangs, try it with an empty program](checking/try-the-tool-with-an-empty-program.md) | macOS 26.5, Clang 17, Clang 22.1 | measured |

### Engines

| Lesson | Programs | Evidence |
|---|---|---|
| [An imitation of the engine is not the engine](engines/an-imitation-of-the-engine-is-not-the-engine.md) | Unreal Engine, C++20 | observed |
| [Keep the names of engine macros out of shared code](engines/keep-engine-macro-names-out-of-shared-code.md) | C++20, Unreal Engine | observed |
| [Turn on only the editor tools that the task needs](engines/turn-on-only-the-tools-that-you-need.md) | Unreal Engine 5.8 | cited |

### Game code

| Lesson | Programs | Evidence |
|---|---|---|
| [Fix the floating-point options, or the same game plays out differently](game-code/fix-floating-point-options.md) | C++20, GCC 12.2, Clang 22.1, Linux, macOS | measured |
| [Round shared numbers once, not in two libraries](game-code/round-shared-numbers-in-one-place.md) | Python, NumPy | observed |
| [A spring that follows a value explodes at a low frame rate](game-code/spring-filter-fixed-step.md) | any engine | measured |

### Light and materials

| Lesson | Programs | Evidence |
|---|---|---|
| [Check the shape when the colour looks wrong](light-and-materials/check-the-shape-when-the-colour-is-wrong.md) | Blender 5.3 | measured |
| [Compare colours area by area, not in the whole picture](light-and-materials/compare-colour-area-by-area.md) | Blender 5.3, Python | measured |
| [Count the pieces in a texture before you set its size](light-and-materials/count-the-pieces-in-a-texture.md) | Blender 5.3 | measured |
| [Fade fine wear to its mean, and keep metal apart from paint](light-and-materials/fade-fine-wear-to-its-mean.md) | Three.js r188, WebGL2 | measured |
| [Find the sun of a photo with several conditions at once](light-and-materials/find-the-sun-with-several-conditions.md) | Blender 5.3 | measured |
| [Keep wear small, or it looks like a mistake](light-and-materials/keep-wear-small.md) | Blender 4.5 | observed |
| [Make far wear from small chips with contrast, not from large stains](light-and-materials/large-stains-did-not-make-a-box-look-used.md) | Blender 5.3.1 | measured |

### Modelling

| Lesson | Programs | Evidence |
|---|---|---|
| [Divide a mesh by its edges, not by its faces](modelling/divide-a-mesh-by-its-edges.md) | Blender 5.3, NumPy | measured |
| [Do not leave two faces in one plane](modelling/do-not-leave-two-faces-in-one-plane.md) | Blender 5.0.1 (module bpy, Cycles) | measured |
| [Judge the shape before you make the mesh](modelling/judge-the-shape-before-you-mesh.md) | Blender 5.3, Python | measured |
| [Leave a wide margin when you skip blocks of a distance field](modelling/leave-a-margin-when-you-skip-empty-blocks.md) | Python, NumPy, scikit-image | measured |
| [Open the mouth of a cave outwards](modelling/open-the-mouth-of-a-cave-outwards.md) | Blender 5.3, Python | observed |
| [Rest objects on the final mesh, not on the formula that made it](modelling/rest-objects-on-the-final-mesh.md) | Blender 5.3 | measured |
| [Rock needs steps and blocks, not more noise](modelling/rock-needs-steps-and-blocks.md) | Blender 5.3 | observed |
| [Set the inputs of Geometry Nodes the new way in Blender 5.3](modelling/set-geometry-nodes-inputs-in-blender-5-3.md) | Blender 5.3 | measured |
| [Sort names the way Blender does before you match by position](modelling/sort-names-the-way-blender-does.md) | Blender, Python | measured |
| [The right size is not the right look](modelling/the-right-size-is-not-the-right-look.md) | Blender 4.5 | measured |

### Performance

| Lesson | Programs | Evidence |
|---|---|---|
| [Bake a 4K texture in quarters when memory is short](performance/bake-4k-textures-in-quarters.md) | Blender 4.5 | measured |
| [Delete many Blender objects in one call](performance/delete-objects-in-one-call.md) | Blender, Python | measured |
| [Make many 3D texts in a separate, empty scene](performance/make-3d-text-in-a-separate-scene.md) | Blender | measured |
| [With 8 GB of memory, render one view per process](performance/render-one-view-per-process-in-8-gb.md) | Blender 5.3, macOS | measured |
| [Stop when the light version of a model is missing](performance/stop-when-a-light-version-is-missing.md) | Blender 5.3, Three.js | measured |

### Real places

| Lesson | Programs | Evidence |
|---|---|---|
| [A small error in pixels does not prove the camera](real-places/a-small-pixel-error-does-not-prove-the-camera.md) | Python | measured |
| [Check if the LiDAR and the map are shifted](real-places/check-if-the-lidar-and-the-map-are-shifted.md) | Blender 5.0, laspy, OpenStreetMap | measured |
| [Check the place and outline of each landmark against the aerial photo](real-places/check-landmarks-against-the-aerial-photo.md) | OpenStreetMap, Blender 5.3 | observed |
| [Count what somebody will have to model before you make the map](real-places/count-what-somebody-has-to-model.md) | Python | measured |
| [Decide where things go, do not scatter them](real-places/decide-where-things-go.md) | Python | observed |
| [Do not bend a measure to make a guess fit](real-places/do-not-bend-a-measure-to-fit-a-guess.md) | Python | observed |
| [Drive a road network before you trust it](real-places/drive-a-road-network-before-you-trust-it.md) | OpenStreetMap, JavaScript | measured |
| [Fill the empty background before you add detail](real-places/fill-the-background-before-the-detail.md) | Blender 5.3 | measured |
| [A road that is right at its points still sinks into the ground between them](real-places/follow-the-ground-between-the-points-of-a-road.md) | Blender, any engine | measured |
| [Get a plan from a 360 photo](real-places/get-a-plan-from-a-360-photo.md) | Python | observed |
| [Get the width of a street from the plots on both sides](real-places/get-street-width-from-the-plots.md) | OpenStreetMap | observed |
| [Keep your own copy of map data that expires](real-places/keep-a-copy-of-map-data-that-expires.md) | Overture Maps | cited |
| [Give LiDAR heights to whole buildings, not to their parts](real-places/lidar-sees-only-the-highest-surface.md) | Blender 5.0, laspy | measured |
| [Measure the curves before you shrink a real map](real-places/measure-the-curves-before-you-shrink-a-map.md) | OpenStreetMap | measured |
| [Get the size of a town from its houses, not the other way round](real-places/size-a-town-from-its-houses.md) | Python | observed |
| [Solve the camera of every photo before you model](real-places/solve-the-camera-of-every-photo.md) | Blender 5.3, Python | measured |
| [Take ideas from a sketch and positions from the map](real-places/start-from-the-map-not-from-the-sketch.md) | OpenStreetMap | measured |
| [Stop when a height tile is missing](real-places/stop-when-a-height-tile-is-missing.md) | Python, elevation rasters | measured |
| [Try a map reader on a second place](real-places/try-a-map-reader-on-a-second-place.md) | OpenStreetMap, Python | observed |
| [Try a map scale with the towns inside it](real-places/try-a-scale-with-the-towns-inside.md) | OpenStreetMap | observed |
| [Write the unit and the coordinate system next to each number](real-places/write-the-unit-next-to-each-number.md) | OpenStreetMap, Python | measured |

### Working with agents

| Lesson | Programs | Evidence |
|---|---|---|
| [Call one tool before you say that an MCP server works](working-with-agents/a-list-of-tools-does-not-mean-that-they-work.md) | MCP clients, DaVinci Resolve, Unity | observed |
| [Ask one reviewer to look and another to read](working-with-agents/ask-one-reviewer-to-look-and-another-to-read.md) | Blender 5.3 | measured |
| [Check a handover by looking for concrete facts in it](working-with-agents/check-a-handover-with-concrete-facts.md) | Claude Code | measured |
| [Check the syntax right after you insert code in a shared file](working-with-agents/check-the-syntax-after-each-insertion.md) | JavaScript, Python | observed |
| [Count the files on the server before you say that they are saved](working-with-agents/count-the-files-on-the-server.md) | Git | measured |
| [Do not build if the edit before it failed](working-with-agents/do-not-build-after-a-failed-edit.md) | Blender 5.3, Python | observed |
| [Do not leave a subagent waiting for more than five minutes](working-with-agents/do-not-leave-a-subagent-waiting.md) | Claude Code | measured |
| [Give each agent a limit before it starts](working-with-agents/give-each-agent-a-limit.md) | Claude Code | measured |
| [Give each parallel build its own temporary files](working-with-agents/give-parallel-builds-their-own-files.md) | Blender, Python | observed |
| [Let somebody use a skill once before you call it reviewed](working-with-agents/let-somebody-use-a-skill-once.md) | Claude Code, Blender 5.0.1 (module bpy) | measured |
| [Look for an hour before you build for a day](working-with-agents/look-for-existing-work-first.md) | GitHub | observed |
| [Make one thing by following a guide before you trust it](working-with-agents/make-one-thing-by-following-the-guide.md) | Blender 5.0 | measured |
| [Open one page of each site before you share out a search](working-with-agents/open-one-page-before-you-share-a-search.md) | AI agents | measured |
| [Give each agent enough work to pay for its start](working-with-agents/pay-the-start-of-an-agent-once.md) | Claude Code | measured |
| [Read the licence and memory need of each model that a 3D generator downloads](working-with-agents/read-the-licences-that-a-3d-generator-downloads.md) | TRELLIS.2 (community port for Apple Silicon), local image-to-3D tools | cited |
| [A backup exists when you have rebuilt something from it](working-with-agents/rebuild-from-a-backup.md) | Python | measured |
| [Count new context, not only answers, when you look at the cost](working-with-agents/reduce-what-enters-the-context.md) | Claude Code | measured |
| [Say what a test build is for, and finish one corner of it](working-with-agents/say-what-a-test-build-is-for.md) | JavaScript | observed |
| [Show a picture as soon as there is something to see](working-with-agents/show-a-picture-early.md) | Blender 5.3 | observed |
| [Try the task without the skill before you publish the skill](working-with-agents/try-the-task-without-the-skill-first.md) | Claude Code, Blender 5.0.1 (module bpy) | measured |
| [Work so that a sudden stop loses nothing](working-with-agents/work-so-that-a-stop-loses-nothing.md) | Claude Code | observed |
| [Write down the other options when you decide, not at the end](working-with-agents/write-the-other-options-when-you-decide.md) | Claude Code | observed |

<!-- /auto:lessons -->
## By program

<!-- auto:programs -->
- **AI agents:** [open-one-page-before-you-share-a-search](working-with-agents/open-one-page-before-you-share-a-search.md)
- **AI judges:** [compare-each-version-with-the-last-one-too](checking/compare-each-version-with-the-last-one-too.md), [give-a-judge-a-good-copy](checking/give-a-judge-a-good-copy.md), [show-a-judge-photos-of-the-place](checking/show-a-judge-photos-of-the-place.md)
- **any 3D program or engine:** [check-between-the-angles-that-a-thing-was-made-for](checking/check-between-the-angles-that-a-thing-was-made-for.md)
- **any checking program:** [try-a-check-on-files-that-are-known-to-be-good](checking/try-a-check-on-files-that-are-known-to-be-good.md)
- **any engine:** [encoded-loop-changes-length](checking/encoded-loop-changes-length.md), [spring-filter-fixed-step](game-code/spring-filter-fixed-step.md), [follow-the-ground-between-the-points-of-a-road](real-places/follow-the-ground-between-the-points-of-a-road.md)
- **any guide written by agents from other people's code:** [check-a-guide-against-its-source-not-its-notes](checking/check-a-guide-against-its-source-not-its-notes.md)
- **any real-time engine:** [latch-short-poses](animation/latch-short-poses.md)
- **Any renderer or engine:** [brightness-does-not-say-that-a-picture-can-be-read](checking/brightness-does-not-say-that-a-picture-can-be-read.md)
- **Blender:** [let-falling-water-speed-up](animation/let-falling-water-speed-up.md), [measure-how-aligned-a-group-is](animation/measure-how-aligned-a-group-is.md), [send-time-around-a-circle](animation/send-time-around-a-circle.md), [look-in-the-middle-of-each-animation](characters/look-in-the-middle-of-each-animation.md), [measure-hand-overlap-in-two-ways](characters/measure-hand-overlap-in-two-ways.md), [a-false-report-can-hide-a-true-one](checking/a-false-report-can-hide-a-true-one.md), [an-edge-score-can-pass-with-no-likeness](checking/an-edge-score-can-pass-with-no-likeness.md), [check-every-combination-of-swappable-parts](checking/check-every-combination-of-swappable-parts.md), [check-that-a-measure-predicts-the-judges](checking/check-that-a-measure-predicts-the-judges.md), [compare-each-version-with-the-last-one-too](checking/compare-each-version-with-the-last-one-too.md), [do-not-save-a-mesh-with-bad-numbers](checking/do-not-save-a-mesh-with-bad-numbers.md), [follow-contacts-down-to-the-floor](checking/follow-contacts-down-to-the-floor.md), [give-a-judge-a-good-copy](checking/give-a-judge-a-good-copy.md), [give-each-small-detail-its-own-camera](checking/give-each-small-detail-its-own-camera.md), [look-at-what-the-failures-have-in-common](checking/look-at-what-the-failures-have-in-common.md), [look-even-when-every-test-passes](checking/look-even-when-every-test-passes.md), [measure-a-complaint-before-you-fix-it](checking/measure-a-complaint-before-you-fix-it.md), [measure-positions-in-world-coordinates](checking/measure-positions-in-world-coordinates.md), [show-a-judge-photos-of-the-place](checking/show-a-judge-photos-of-the-place.md), [tell-blender-that-a-property-changed](checking/tell-blender-that-a-property-changed.md), [check-the-shape-when-the-colour-is-wrong](light-and-materials/check-the-shape-when-the-colour-is-wrong.md), [compare-colour-area-by-area](light-and-materials/compare-colour-area-by-area.md), [count-the-pieces-in-a-texture](light-and-materials/count-the-pieces-in-a-texture.md), [find-the-sun-with-several-conditions](light-and-materials/find-the-sun-with-several-conditions.md), [keep-wear-small](light-and-materials/keep-wear-small.md), [large-stains-did-not-make-a-box-look-used](light-and-materials/large-stains-did-not-make-a-box-look-used.md), [divide-a-mesh-by-its-edges](modelling/divide-a-mesh-by-its-edges.md), [judge-the-shape-before-you-mesh](modelling/judge-the-shape-before-you-mesh.md), [open-the-mouth-of-a-cave-outwards](modelling/open-the-mouth-of-a-cave-outwards.md), [rest-objects-on-the-final-mesh](modelling/rest-objects-on-the-final-mesh.md), [rock-needs-steps-and-blocks](modelling/rock-needs-steps-and-blocks.md), [set-geometry-nodes-inputs-in-blender-5-3](modelling/set-geometry-nodes-inputs-in-blender-5-3.md), [sort-names-the-way-blender-does](modelling/sort-names-the-way-blender-does.md), [the-right-size-is-not-the-right-look](modelling/the-right-size-is-not-the-right-look.md), [bake-4k-textures-in-quarters](performance/bake-4k-textures-in-quarters.md), [delete-objects-in-one-call](performance/delete-objects-in-one-call.md), [make-3d-text-in-a-separate-scene](performance/make-3d-text-in-a-separate-scene.md), [render-one-view-per-process-in-8-gb](performance/render-one-view-per-process-in-8-gb.md), [stop-when-a-light-version-is-missing](performance/stop-when-a-light-version-is-missing.md), [check-if-the-lidar-and-the-map-are-shifted](real-places/check-if-the-lidar-and-the-map-are-shifted.md), [check-landmarks-against-the-aerial-photo](real-places/check-landmarks-against-the-aerial-photo.md), [fill-the-background-before-the-detail](real-places/fill-the-background-before-the-detail.md), [follow-the-ground-between-the-points-of-a-road](real-places/follow-the-ground-between-the-points-of-a-road.md), [lidar-sees-only-the-highest-surface](real-places/lidar-sees-only-the-highest-surface.md), [solve-the-camera-of-every-photo](real-places/solve-the-camera-of-every-photo.md), [ask-one-reviewer-to-look-and-another-to-read](working-with-agents/ask-one-reviewer-to-look-and-another-to-read.md), [do-not-build-after-a-failed-edit](working-with-agents/do-not-build-after-a-failed-edit.md), [give-parallel-builds-their-own-files](working-with-agents/give-parallel-builds-their-own-files.md), [make-one-thing-by-following-the-guide](working-with-agents/make-one-thing-by-following-the-guide.md), [show-a-picture-early](working-with-agents/show-a-picture-early.md)
- **Blender 5.0.1 (module bpy:** [do-not-leave-two-faces-in-one-plane](modelling/do-not-leave-two-faces-in-one-plane.md)
- **Blender 5.0.1 (module bpy):** [keep-the-whole-name-when-you-match-by-name](checking/keep-the-whole-name-when-you-match-by-name.md), [let-somebody-use-a-skill-once](working-with-agents/let-somebody-use-a-skill-once.md), [try-the-task-without-the-skill-first](working-with-agents/try-the-task-without-the-skill-first.md)
- **C++:** [see-each-check-fail-once](checking/see-each-check-fail-once.md), [an-imitation-of-the-engine-is-not-the-engine](engines/an-imitation-of-the-engine-is-not-the-engine.md), [keep-engine-macro-names-out-of-shared-code](engines/keep-engine-macro-names-out-of-shared-code.md), [fix-floating-point-options](game-code/fix-floating-point-options.md)
- **Clang:** [try-the-tool-with-an-empty-program](checking/try-the-tool-with-an-empty-program.md), [try-the-tool-with-an-empty-program](checking/try-the-tool-with-an-empty-program.md), [fix-floating-point-options](game-code/fix-floating-point-options.md)
- **Claude Code:** [check-a-handover-with-concrete-facts](working-with-agents/check-a-handover-with-concrete-facts.md), [do-not-leave-a-subagent-waiting](working-with-agents/do-not-leave-a-subagent-waiting.md), [give-each-agent-a-limit](working-with-agents/give-each-agent-a-limit.md), [let-somebody-use-a-skill-once](working-with-agents/let-somebody-use-a-skill-once.md), [pay-the-start-of-an-agent-once](working-with-agents/pay-the-start-of-an-agent-once.md), [reduce-what-enters-the-context](working-with-agents/reduce-what-enters-the-context.md), [try-the-task-without-the-skill-first](working-with-agents/try-the-task-without-the-skill-first.md), [work-so-that-a-stop-loses-nothing](working-with-agents/work-so-that-a-stop-loses-nothing.md), [write-the-other-options-when-you-decide](working-with-agents/write-the-other-options-when-you-decide.md)
- **Cycles):** [do-not-leave-two-faces-in-one-plane](modelling/do-not-leave-two-faces-in-one-plane.md)
- **DaVinci Resolve:** [a-list-of-tools-does-not-mean-that-they-work](working-with-agents/a-list-of-tools-does-not-mean-that-they-work.md)
- **elevation rasters:** [stop-when-a-height-tile-is-missing](real-places/stop-when-a-height-tile-is-missing.md)
- **ffmpeg:** [encoded-loop-changes-length](checking/encoded-loop-changes-length.md), [test-colour-with-colours-not-with-grey](checking/test-colour-with-colours-not-with-grey.md)
- **GCC:** [fix-floating-point-options](game-code/fix-floating-point-options.md)
- **Git:** [a-count-can-hide-a-refused-command](checking/a-count-can-hide-a-refused-command.md), [count-the-files-on-the-server](working-with-agents/count-the-files-on-the-server.md)
- **GitHub:** [look-for-existing-work-first](working-with-agents/look-for-existing-work-first.md)
- **JavaScript:** [say-what-you-are-counting](checking/say-what-you-are-counting.md), [drive-a-road-network-before-you-trust-it](real-places/drive-a-road-network-before-you-trust-it.md), [check-the-syntax-after-each-insertion](working-with-agents/check-the-syntax-after-each-insertion.md), [say-what-a-test-build-is-for](working-with-agents/say-what-a-test-build-is-for.md)
- **laspy:** [check-if-the-lidar-and-the-map-are-shifted](real-places/check-if-the-lidar-and-the-map-are-shifted.md), [lidar-sees-only-the-highest-surface](real-places/lidar-sees-only-the-highest-surface.md)
- **Linux:** [run-the-checks-on-each-system](checking/run-the-checks-on-each-system.md), [fix-floating-point-options](game-code/fix-floating-point-options.md)
- **local image-to-3D tools:** [read-the-licences-that-a-3d-generator-downloads](working-with-agents/read-the-licences-that-a-3d-generator-downloads.md)
- **macOS:** [run-the-checks-on-each-system](checking/run-the-checks-on-each-system.md), [try-the-tool-with-an-empty-program](checking/try-the-tool-with-an-empty-program.md), [fix-floating-point-options](game-code/fix-floating-point-options.md), [render-one-view-per-process-in-8-gb](performance/render-one-view-per-process-in-8-gb.md)
- **MCP clients:** [a-list-of-tools-does-not-mean-that-they-work](working-with-agents/a-list-of-tools-does-not-mean-that-they-work.md)
- **NumPy:** [do-not-save-a-mesh-with-bad-numbers](checking/do-not-save-a-mesh-with-bad-numbers.md), [round-shared-numbers-in-one-place](game-code/round-shared-numbers-in-one-place.md), [divide-a-mesh-by-its-edges](modelling/divide-a-mesh-by-its-edges.md), [leave-a-margin-when-you-skip-empty-blocks](modelling/leave-a-margin-when-you-skip-empty-blocks.md)
- **OpenStreetMap:** [check-if-the-lidar-and-the-map-are-shifted](real-places/check-if-the-lidar-and-the-map-are-shifted.md), [check-landmarks-against-the-aerial-photo](real-places/check-landmarks-against-the-aerial-photo.md), [drive-a-road-network-before-you-trust-it](real-places/drive-a-road-network-before-you-trust-it.md), [get-street-width-from-the-plots](real-places/get-street-width-from-the-plots.md), [measure-the-curves-before-you-shrink-a-map](real-places/measure-the-curves-before-you-shrink-a-map.md), [start-from-the-map-not-from-the-sketch](real-places/start-from-the-map-not-from-the-sketch.md), [try-a-map-reader-on-a-second-place](real-places/try-a-map-reader-on-a-second-place.md), [try-a-scale-with-the-towns-inside](real-places/try-a-scale-with-the-towns-inside.md), [write-the-unit-next-to-each-number](real-places/write-the-unit-next-to-each-number.md)
- **Overture Maps:** [keep-a-copy-of-map-data-that-expires](real-places/keep-a-copy-of-map-data-that-expires.md)
- **Playwright:** [change-the-state-of-a-viewer-in-its-tests](checking/change-the-state-of-a-viewer-in-its-tests.md)
- **Python:** [measure-how-aligned-a-group-is](animation/measure-how-aligned-a-group-is.md), [a-false-report-can-hide-a-true-one](checking/a-false-report-can-hide-a-true-one.md), [an-edge-score-can-pass-with-no-likeness](checking/an-edge-score-can-pass-with-no-likeness.md), [check-that-a-measure-predicts-the-judges](checking/check-that-a-measure-predicts-the-judges.md), [do-not-save-a-mesh-with-bad-numbers](checking/do-not-save-a-mesh-with-bad-numbers.md), [keep-the-whole-name-when-you-match-by-name](checking/keep-the-whole-name-when-you-match-by-name.md), [look-at-what-the-failures-have-in-common](checking/look-at-what-the-failures-have-in-common.md), [repeating-a-test-does-not-prove-it](checking/repeating-a-test-does-not-prove-it.md), [say-what-you-are-counting](checking/say-what-you-are-counting.md), [score-each-opening-on-its-own](checking/score-each-opening-on-its-own.md), [see-each-check-fail-once](checking/see-each-check-fail-once.md), [round-shared-numbers-in-one-place](game-code/round-shared-numbers-in-one-place.md), [compare-colour-area-by-area](light-and-materials/compare-colour-area-by-area.md), [judge-the-shape-before-you-mesh](modelling/judge-the-shape-before-you-mesh.md), [leave-a-margin-when-you-skip-empty-blocks](modelling/leave-a-margin-when-you-skip-empty-blocks.md), [open-the-mouth-of-a-cave-outwards](modelling/open-the-mouth-of-a-cave-outwards.md), [sort-names-the-way-blender-does](modelling/sort-names-the-way-blender-does.md), [delete-objects-in-one-call](performance/delete-objects-in-one-call.md), [a-small-pixel-error-does-not-prove-the-camera](real-places/a-small-pixel-error-does-not-prove-the-camera.md), [count-what-somebody-has-to-model](real-places/count-what-somebody-has-to-model.md), [decide-where-things-go](real-places/decide-where-things-go.md), [do-not-bend-a-measure-to-fit-a-guess](real-places/do-not-bend-a-measure-to-fit-a-guess.md), [get-a-plan-from-a-360-photo](real-places/get-a-plan-from-a-360-photo.md), [size-a-town-from-its-houses](real-places/size-a-town-from-its-houses.md), [solve-the-camera-of-every-photo](real-places/solve-the-camera-of-every-photo.md), [stop-when-a-height-tile-is-missing](real-places/stop-when-a-height-tile-is-missing.md), [try-a-map-reader-on-a-second-place](real-places/try-a-map-reader-on-a-second-place.md), [write-the-unit-next-to-each-number](real-places/write-the-unit-next-to-each-number.md), [check-the-syntax-after-each-insertion](working-with-agents/check-the-syntax-after-each-insertion.md), [do-not-build-after-a-failed-edit](working-with-agents/do-not-build-after-a-failed-edit.md), [give-parallel-builds-their-own-files](working-with-agents/give-parallel-builds-their-own-files.md), [rebuild-from-a-backup](working-with-agents/rebuild-from-a-backup.md)
- **scikit-image:** [leave-a-margin-when-you-skip-empty-blocks](modelling/leave-a-margin-when-you-skip-empty-blocks.md)
- **Shell:** [a-count-can-hide-a-refused-command](checking/a-count-can-hide-a-refused-command.md)
- **Three.js:** [change-the-state-of-a-viewer-in-its-tests](checking/change-the-state-of-a-viewer-in-its-tests.md), [stop-when-a-light-version-is-missing](performance/stop-when-a-light-version-is-missing.md)
- **Three.js r:** [fade-fine-wear-to-its-mean](light-and-materials/fade-fine-wear-to-its-mean.md)
- **TRELLIS.2 (community port for Apple Silicon):** [read-the-licences-that-a-3d-generator-downloads](working-with-agents/read-the-licences-that-a-3d-generator-downloads.md)
- **Unity:** [a-list-of-tools-does-not-mean-that-they-work](working-with-agents/a-list-of-tools-does-not-mean-that-they-work.md)
- **Unreal Engine:** [an-imitation-of-the-engine-is-not-the-engine](engines/an-imitation-of-the-engine-is-not-the-engine.md), [keep-engine-macro-names-out-of-shared-code](engines/keep-engine-macro-names-out-of-shared-code.md), [turn-on-only-the-tools-that-you-need](engines/turn-on-only-the-tools-that-you-need.md)
- **WebGL:** [fade-fine-wear-to-its-mean](light-and-materials/fade-fine-wear-to-its-mean.md)
<!-- /auto:programs -->

## Add one

Copy [TEMPLATE.md](TEMPLATE.md) to `learnings/<topic>/<name>.md`, fill it in and run
`python3 scripts/sync_docs.py`. It writes the lists on this page. See [CONTRIBUTING.md](../CONTRIBUTING.md).

A lesson is not deleted when it stops being true. Its status changes to `retired`, and the text says why.
