# Build and check a game from the command line

Builds, tests, imports, caches, big files and versions, without a person clicking. After the build,
[ship a game](ship-a-game.md) takes over.

**How far to trust it.** **Measured**: we ran it, scripts and output in [build-automation/](https://github.com/rotprods/gamedev-agent-kit/blob/main/lab/guide-tests/build-automation/RESULTS.md)
(Godot 4.5-stable and Git 2.43 on one 4-core Linux machine). Everything else is **read**. No Unity or Unreal build was run.
## Order of work
1. Pin the engine version and print it. Start from a fresh clone, without `.godot/` or `Library/`.
2. Import headless. Check every script. Run the tests and require a finish line.
3. Export. Check that the file exists, its size is in range, it starts and its log is clean.
4. Keep the artefact, symbols, log and commit id together.
## Never trust the exit code alone (measured, Godot 4.5)
| Command, `--headless` | Script with a parse error | Scene that calls a method on null |
|---|---|---|
| `--import` | exit 0 | exit 0, nothing printed |
| `--check-only --script x.gd` | **exit 1** | exit 0, nothing printed |
| `--quit-after 5` (run the scene) | exit 0 | exit 0 |
| `--export-pack` | exit 0, pack written | exit 0, pack written |
| `--main-pack p.pck --quit-after 5` | exit 0 | exit 0 |

- Where a script was loaded or run, an `ERROR` or `SCRIPT ERROR` line was printed. So read the log.
- **A broken script that nothing loads passes import and export**: exit 0, no error line.
- Fail on any line that starts with `SCRIPT ERROR`, `ERROR` or `Parse Error`.
- Run `--import` first, then `--check-only` once for each `.gd` file. It does not find null calls.
- `--check-only` also fails a **good** script that uses an autoload name (exit 1). Cover those by loading them in a test.
- Before the first `--import` it fails on `class_name` types.
- Export can fail loudly: `--export-release` without export templates exits 1.
- A tool script (`--script`, extends `SceneTree`) that errors before `quit()` never exits. We killed it after 15 s.
- So give every engine command a timeout. A hang is a failure.
- `quit(3)` does return 3. Use `quit(1)` for your own failed checks.
- A half-written `export_presets.cfg` prints `ERROR` lines and still exits 0. Keep `runnable`, `include_filter`,
  `exclude_filter` and the `[preset.0.options]` section.
## Commands by engine
| Engine | Build | Test | Trap |
|---|---|---|---|
| Godot | `--headless --export-release "<preset>" out` | your `SceneTree` script | Needs editor binary and export templates |
| Unity | `-batchmode -executeMethod <Class.Method>` | `-batchmode -runTests -testPlatform <p> -testResults r.xml` | Exit codes are not defined for every component |
| Unreal | `RunUAT BuildCookRun -project=... -cook -build -stage -pak -archive` | editor `-unattended -nullrhi -ExecCmds="automation RunTests X;quit"` | A crash can end the run before `quit` |
| Web | the bundler (`vite build`) | a headless browser | Sub-folder paths |

- Godot keeps passwords and keys in `.godot/export_credentials.cfg`. A fresh clone lacks it. Inject it from the CI secrets.
- Unity: parse the NUnit XML. Fail if the file is missing, old, or holds 0 tests.
- Unreal ([ue4cli](https://github.com/adamrehn/ue4cli), written for UE4): after a test run, check the log for `RequestExit` or
  `RequestExitWithStatus` (4.27 on). Neither one means the editor died.
- Web: set the base path (`--base=./` or the real folder). Serve the build from a sub-folder and count 404s.
## Caches
| Engine | Cache | Cache key |
|---|---|---|
| Godot | `.godot/` | engine version plus hash of sources |
| Unity | `Library/` | platform plus hash of `Assets`, `Packages`, `ProjectSettings` |

- GitHub Actions cache entries never change. A fixed key is saved only once. Put a content hash in the key.
- Add `restore-keys` with a shorter prefix, so a near miss still helps.
- A repository holds 10 GB of caches. Entries unused for a week are dropped.

Measured, Godot, 120 noise images: empty project 4.9 s, cold 5.6 s, warm 5.0 s, cache copied elsewhere 5.5 s
(no texture rebuilt).

- A restored `.godot/` survives new file times and a new path. You do not need to fix timestamps.
- For a small project the engine start is most of the time. Measure before you build a cache.
- `.godot/` was as large as the sources (23.6 MB each, noise images).
## Big files
- GitHub warns above 50 MiB a file and blocks above 100 MiB.
- Git LFS takes files up to 2 GB (Free, Pro), 4 GB (Team), 5 GB (Cloud). Free and Pro include 10 GiB stored and 10 GiB a month.

Measured, 8 binary files of 2 MB with 10 versions each, local server:

| Clone | `.git` size | Time |
|---|---|---|
| Full | 160 MB | 1.49 s |
| `--depth=1` | 16 MB | 0.20 s |
| `--filter=blob:none` | 16 MB | 0.21 s |
| Git LFS | 16 MB | 0.14 s |

- LFS does not shrink the server: it still held 160 MB.
- A blobless clone keeps all commits. `log --oneline` works offline; `log --stat` and old checkouts fail (exit 128).
- A CI job without LFS gets small pointer files (132 bytes here) instead of assets. The build may still pass.
- **Check:** fail if any asset starts with `version https://git-lfs`.
- Add `.gitattributes` before the first binary. Later means rewriting history.
## Version and reproduce
- Version from tags: `major.minor` from the latest tag, patch from the commit count since it.
- That needs full history (`fetch-depth: 0`). A shallow clone counts wrong.
- Write version and commit id into the build. Show them on screen and in crash reports.
- Godot `--export-pack` gave the same bytes twice, after deleting the cache, and from another folder (measured).
- This covers the data pack only, with textures and no scripts. Release binaries were not compared.
- **Check:** build twice, compare SHA-256. Where they differ, find the time stamp or random id.
## Validate content before a merge
Exit non-zero on: an oversized or untracked binary; a stray LFS pointer; a missing `.meta` (Unity) or `.import`
(Godot); a script that fails `--check-only` (autoload users aside); error lines in a log; a report with 0 tests.
**Check the checker:** plant one of each fault.
## Not run by anyone here
Unity and Unreal builds, caches and exit codes. Unreal's shared derived data cache. Godot release export with templates.
Android, iOS, console and signing. A real remote server: our clone times are from the local disk.
## Sources
Opened 2026-12-31.
- godot-docs (CC BY 3.0): [command line](https://github.com/godotengine/godot-docs/blob/stable/tutorials/editor/command_line_tutorial.rst), [exporting](https://github.com/godotengine/godot-docs/blob/stable/tutorials/export/exporting_projects.rst), [version control](https://github.com/godotengine/godot-docs/blob/stable/tutorials/best_practices/version_control_systems.rst)
- [Godot main.cpp](https://github.com/godotengine/godot/blob/master/main/main.cpp) (MIT)
- GameCI [builder docs](https://github.com/game-ci/documentation/blob/main/docs/03-github/04-builder.mdx), [custom build options](https://github.com/game-ci/documentation/blob/main/docs/05-gitlab/04-custom-build-options.mdx) (`-executeMethod`; MIT)
- [Unity Test Framework command line](https://github.com/needle-mirror/com.unity.test-framework/blob/master/Documentation~/reference-command-line.md) (mirror, Unity licence; read only)
- [ue4cli](https://github.com/adamrehn/ue4cli) (MIT)
- [Git LFS pointer spec](https://github.com/git-lfs/git-lfs/blob/main/docs/spec.md) (MIT)
- Git [clone](https://github.com/git/git/blob/master/Documentation/git-clone.adoc) and [partial clone](https://github.com/git/git/blob/master/Documentation/technical/partial-clone.adoc) (GPL-2.0; read only)
- GitHub docs (CC BY 4.0): [large files](https://github.com/github/docs/blob/main/content/repositories/working-with-files/managing-large-files/about-large-files-on-github.md), [Git LFS](https://github.com/github/docs/blob/main/content/repositories/working-with-files/managing-large-files/about-git-large-file-storage.md), [limit values](https://github.com/github/docs/blob/main/data/variables/large_files.yml)
- [actions/cache](https://github.com/actions/cache) (MIT)
- [Vite build guide](https://github.com/vitejs/vite/blob/main/docs/guide/build.md) (MIT)
Not read: docs.unity3d.com and reproducible-builds.org (blocked), Epic's build documentation.
