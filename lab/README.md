# Lab

Experiments. Nothing in the skills or the plugin needs them, except one script: `bridges/godot-blender/roundtrip.py`.

| Folder | State |
|---|---|
| [`bridges`](bridges/README.md) | one works, two convert some data, the rest are plans or notes |
| [`graph`](graph/README.md) | which project leads to which, as JSON. Checked against the registry |
| [`room-kit`](room-kit/README.md) | a small game core in C++ and its Unreal plugin. The core is tested. The plugin was never compiled with the real engine |
| [`local-ci`](local-ci/README.md) | runs your checks on a clean copy of what you commit. 24 tests on Linux. This repository does not use it |
| [`source-study`](source-study/README.md) | reads other projects at a distance with several agents, and proves what was read. Tested, and used for [these pages](../docs/sources/README.md) |
| [`planner`](planner/README.md) | turns a sentence into a list of tasks by looking for key words |
