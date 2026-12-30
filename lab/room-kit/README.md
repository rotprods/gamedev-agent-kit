# Kit: a small game core in C++ without an engine

One room with a character, a key, a door and a swinging lamp. It shows how to keep the rules out of the
engine and how to test them. The method is in the guide
[Keep the rules of the game out of the engine](../../docs/guides/game-rules-in-cpp.md).

It needs a C++20 compiler, `bash`, `python3`, `perl` and `timeout`. On macOS, `timeout` comes with
`brew install coreutils`.

```bash
bash tools/gate.sh                           # everything except the engine
CXX=clang++ CLANG=clang++ bash tools/gate.sh # with another compiler
UE_ROOT=/path/to/UE_5.8 bash tools/gate.sh   # also compiles the plugin with Unreal
bash tools/gate.sh flags                     # also compares the result between compiler options
```

| File | Content |
|---|---|
| `core/room.hpp` | Rules of the room, fixed step clock, save and hash |
| `core/replay.hpp` | Reference game and its expected hash |
| `core/layout.hpp` | Checks an assembly: gaps, overlaps, floating or scaled parts |
| `tests/tests.cpp` | 13 tests of the core |
| `tests/adapter_tests.cpp` | 9 tests of the real adapter against the simulated API |
| `tests/ue_shim/` | Minimal imitation of the Unreal API. **It is not the engine** |
| `adapters/unreal/RoomKit/` | Plugin for Unreal 5.5 or later |
| `tools/gate.sh` | Quality gate. Exit code 0 = it can be merged |
| `tools/unreal.sh` | `stage`, `build` and `test` of the plugin |

## Take it to Unreal

```bash
bash tools/unreal.sh stage <Project>/Plugins
UE_ROOT=<engine> bash tools/unreal.sh build
UE_ROOT=<engine> bash tools/unreal.sh test <Project>/<Project>.uproject
```

Do not copy `adapters/unreal/RoomKit` by hand: it lacks the core, which `stage` adds. `stage` replaces a
`RoomKit` folder that is already there.

## State

- Gate passed on macOS 26.5 (ARM) with Apple clang 17 and Clang 22.1.7. An earlier version passed on Linux
  with GCC 12.2 and Clang 22.1.
- With Apple clang on that macOS, the address sanitizer hangs on an empty program. The gate says so and uses
  only the undefined behaviour one. With Clang 22.1.7 both ran (last run: 2026-12-30).
- **Never compiled with the real Unreal.** `build` and `test` have never been run.
- Not tested on Windows.
