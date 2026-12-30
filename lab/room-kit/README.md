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
| `tests/unreal_script.sh` | Tests of `tools/unreal.sh` with a false engine. It compiles nothing |
| `adapters/unreal/RoomKit/` | Plugin for Unreal 5.5 or later |
| `adapters/unreal/RoomHost/` | Empty C++ project where the plugin is tested |
| `tools/gate.sh` | Quality gate. Exit code 0 = it can be merged |
| `tools/unreal.sh` | `doctor`, `stage`, `build`, `project` and `test` of the plugin |

## Take it to Unreal

`UE_ROOT` is the folder that holds `Engine/`. On macOS, the Epic Games Launcher puts it in the shared
users folder, as `Epic Games/UE_5.8`.

```bash
export UE_ROOT="<engine>"
bash tools/unreal.sh doctor                              # what is missing on this computer
bash tools/unreal.sh build                               # the plugin on its own
bash tools/unreal.sh project <new folder>                # an empty C++ project with the plugin
bash tools/unreal.sh test <new folder>/RoomHost.uproject # compiles it and runs the test in the editor
```

For a project that you already have: `bash tools/unreal.sh stage <Project>/Plugins`, and then `test` with its
`.uproject`. Its editor target must be called `<Project>Editor`.

`test` reads the JSON report of the engine and not the log, because the log writes the result
in the language of the computer.
The [command line is the one that Epic documents](https://dev.epicgames.com/documentation/unreal-engine/run-automation-tests-in-unreal-engine).

On macOS, the engine needs the full Xcode. [Epic's table](https://dev.epicgames.com/documentation/unreal-engine/macos-development-requirements-for-unreal-engine)
gives the version for each engine. For 5.8 it asks for 26.0 or later, recommends 26.1.1 and says that 26.4 does not work with it.

Do not copy `adapters/unreal/RoomKit` by hand: it lacks the core, which `stage` adds. `stage` replaces a
`RoomKit` folder that is already there.

## State

- Gate passed on macOS 26.5 (ARM) with Apple clang 17 and Clang 22.1.7. An earlier version passed on Linux
  with GCC 12.2 and Clang 22.1.
- With Apple clang on that macOS, the address sanitizer hangs on an empty program. The gate says so and uses
  only the undefined behaviour one. With Clang 22.1.7 both ran (last run: 2026-12-30).
- **Never compiled with the real Unreal.** `build`, `project` and `test` have only run with a false engine, which copies
  the names and options of the real one. The world subsystem and the test flags were compared with the public
  documentation of 5.9 (2026-12-30). `EAutomationTestFlags_ApplicationContextMask` is not in that page: it comes from
  public plugins that compile with 5.5 to 5.8.
- `doctor` ran on a Mac without Xcode. Its checks of the version of Xcode have not run with a real engine.
- Not tested on Windows.
