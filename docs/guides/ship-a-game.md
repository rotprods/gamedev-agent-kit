# Ship a game: saves, controls, screens, stores and purchases

From "it runs in the editor" to "a player can buy it, save, and play it with a pad". Multiplayer is not covered here.

**How far to trust it.** All of it is **read**: seen in the source of
[awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills) ("the pack" below, nearly
all of it) and [Claude-Code-Game-Studios](https://github.com/Donchitos/Claude-Code-Game-Studios). We ran none of it and
shipped no game with it. Much is prose, not proved by code. **Reported** marks an author's own run, **idea**
something nobody tried.

**Fees, waiting times and store rules change.** Check the store's own page before you act.

## Decide first

- **Stores and date.** The waiting times of step 1 cannot be shortened by code.
- **PC, phone, web, console.** It fixes text size, safe area, input and where saves go.
- **Cloud saves, things sold in the game, a server.** Steps 2 and 5.
- **AI-made files, or AI content made while the game runs.** Store declarations (step 7).

**Short of time:** steps 1 and 2, the binding audit (step 3) and the exported build on a clean machine (step 6).

## 1. Start the store clock

Steam, as the pack's author checked it on 2026-11-30:

| Gate | Time or fee |
|---|---|
| Fee per app | USD 100, earned back after USD 1,000 |
| Between paying and releasing (first few titles) | 21 days |
| Store page public as "Coming Soon" | at least 2 weeks. It starts only when a person clicks "Post as Coming Soon" |
| Store review | about 3 to 5 business days. Ask at least 7 business days ahead |
| Tax checks | 2 to 30 days |
| Release | by hand. Nothing releases by itself |

- **Google Play:** since 2026-08-31, new apps and updates need target API level 36. Our sources give no Play fees, review
  times or testing rules: read them in the Play Console first.
- **itch.io:** no waiting times in our sources.

## 2. Saves that survive a crash and a new version

1. Put a version number in every save.
2. Write `path.tmp`. Rename the old file to `path.bak`. Rename the temporary file to `path`.
3. The loader tries `path`, then `path.bak`.
4. Refuse a save from a newer version. Upgrade an older one step by step, and keep every step.
5. Keep one real save from each shipped version as a test file, and load all of them before each release.
6. If you had to load `.bak`, do not rename the broken file over it at the next save, or your only good copy is gone
   (idea, ours).

| Trap | What you see | Do |
|---|---|---|
| Godot calls no `fsync` on flush or close | A power cut loses the newest save | Keep the `.bak` |
| Godot on Windows deletes the target before a rename | A moment with no main file | The loader tries `.bak` |
| JSON numbers load as floats (Godot) | Saved version 3 loads as 3.0, so the upgrade step is not found | Convert with `int()` |
| Integers above 2^53 in a reader that uses doubles | Ids and random seeds change | Save them as text |
| A save that can run code (Godot) | A shared save file runs a script while it loads | Load plain data only |

The last row: `str_to_var`, `get_var` with objects, a `ConfigFile` with objects, `ResourceLoader` on a replaceable `.tres`.

**Check:** cut the main file in half: the `.bak` values load. Save `{version: 3, seed: 2^60 + 1}`, load, compare types and values.

### Cloud saves

- **A failed load must never save.** Mark the session as not loaded, or defaults overwrite real progress.
- A write that reported failure may have happened. Rewriting the whole state is safe, repeating "add 100" is not.
- Accept an upload only if the server still has the revision that the game started from. Remember the last accepted save id,
  so a repeat is not applied twice.
- **Steam Auto-Cloud** uploads after the game exits and downloads before the next launch, so a save made during play is not
  in the cloud yet. Set the quotas, or it stays off. Set the cross-platform OS option on every root, or later ports will not
  sync. Keep `.tmp` files out of the pattern. With Dynamic Cloud Sync, reload files that change during a session. **Check:**
  in the Steam console, `testappcloudpaths <AppId>`, `set_spew_level 4 4`, then save, quit and read the upload lines.

## 3. Controls, bindings and pads

1. Give every action a keyboard or mouse binding **and** a pad binding.
2. Bind key positions, not letters, or WASD moves about on a French keyboard. Show the letter of the player's layout.
3. Let the player rebind, and save the bindings with the settings. In Godot, a captured pad event keeps device 0: store
   device -1, or the binding works on one pad only.
4. With Steam Input on, every pad looks like an Xbox pad. Ask Steam for the type before you pick button pictures.
5. Time input buffers with game time. A wall clock runs on during pause and hit-stop.
6. Give the sticks a radial dead zone, rescaled so that the rim still gives 1:

```
m = sqrt(x*x + y*y)                       x, y = stick axes, -1 to 1
if m <= d:  out = (0, 0)                  d = dead zone, 0 to under 1, start at 0.2
else:       s = min((m - d) / (1 - d), 1) ^ e
            out = (x / m * s, y / m * s)  e = response curve exponent, 1 = linear
```

**Binding audit.** A script exits with code 1 when an action lacks one of the two bindings, or two actions share an exact
event (axis direction and modifiers count). List pairs that are never active together as allowed.
**Check:** add an action with only a key and run it.

**A test that injects an action proves the handler, not the binding.** In Unreal, check the mapping in Play with
`showdebug enhancedinput`. Add the mapping context in `PawnClientRestart` or the PlayerController: in `BeginPlay` the pawn may
not be possessed yet. See also [editor calls that fail silently](editors-that-say-success.md#unreal-other-silent-failures).

**Check by hand:** play from start to quit with the pad only. Rebind with a second pad and a French layout.

## 4. Text size, safe area and screen shapes

The pack quotes Microsoft's Xbox accessibility guidelines 101 and 102:

| What | Value |
|---|---|
| Default text at 1080p, console and TV | at least 26 px |
| Default text at 1080p, PC | at least 18 px |
| Text scaling | up to 200 % with nothing lost |
| Contrast | 4.5:1 for text, 3:1 for large text and key pictures |
| Meaning | never by colour alone |

The second source's web check flags only text under 14 px at 1080p or contrast under 3:1: a floor for bugs, not the target.
Over a moving 3D scene, see [text that reads](rooms-and-interface.md#7-text-that-reads-over-a-3d-scene).

**Safe area on phones** (notches and rounded corners):

- Godot: cut the display's safe area by the window rectangle, convert to interface units, round the margins up, and set them on
  a full-screen `MarginContainer`. Run it again when the viewport size changes.
- Unity: set `anchorMin` and `anchorMax` from `Screen.safeArea` divided by the screen size.
- An empty rectangle during rotation: keep the last layout.
- **Check:** test the fit function with made-up rectangles, then a real phone.

**Screen sweep.** Capture each screen at 1280 x 720, 2560 x 1080 and 1080 x 2340 and look for clipping and overlap. Godot's
headless renderer draws nothing, so capture under `xvfb-run` on Linux. A script then fails a screen where no control has
focus. Drive every menu without a pointer, with Back and reopen.

## 5. Purchases and rewards

1. Give each request an id and each purchase a transaction id.
2. Queue store callbacks for the game's update.
3. Grant at most once. A closed advert is not a reward. A submitted order is not an owned item.
4. With a server: store the outcome by player plus request id, and allow one grant by player plus reward period across
   devices. Write receipt, grant and balance in one transaction, with server time.

**Check** against a fake store first: no advert to show, closed without reward, reward before and after close, duplicate,
stale, timeout then late answer, pending, restore, restart between payment and grant. Then the store's real sandbox.

## 6. Check the exported build, not the editor

**Godot 4**

- In a release export, an engine method (`sprite.hide()`) called on a null or freed typed variable closes the game with nothing
  in the log. Other null errors, calls of your own script's methods included, give null and run on. `assert()` is gone
  (**reported**, 4.8 on Linux). Give testers `--export-debug` builds.
- `print()` is written in blocks, so a crash loses the end of the log. Set `run/flush_stdout_on_print`. Print the version at
  start and one line per event.
- A `.csv` imports as a translation: reading the raw file fails only in the build.
- Smoke run, with no export templates needed:

```
godot --headless --export-pack "<preset name>" game.pck
godot --headless --main-pack game.pck --quit-after 300
```

  Fail on any `SCRIPT ERROR` or `ERROR:` line. It loads only what was packed, so it finds files the export filters left out.
  It does not prove the release binary: run that too. **Check:** remove a needed text file from the include filter.

**Unity**

- New projects from 6.6 enter Play without a domain reload, so static values carry over between runs. A build never does this.
  Reset them with `RuntimeInitializeOnLoadMethod(SubsystemRegistration)`.
- A Windows build from 6.7 needs three Visual C++ runtime DLLs beside `UnityPlayer.dll`. An upload that drops them fails with
  `VCRUNTIME140.dll` not found, and a developer PC hides it.

**Any engine**

- Start the shipped folder on a clean machine.
- Require a finish line and a named passed test. A run with no tests, or an old report file, looks green.
- Keep test hooks out of releases. To drive a build, see [play a game with an agent](play-a-game-with-an-agent.md).
- Measure [performance](performance.md) in the build.

## 7. Upload, and declare what you used

**AI content.** List each shipped file with its maker (hand, AI, third party).

- **Steam** asks in the Content Survey, and treats two kinds apart: AI content made before release that ships (art, audio,
  text, translation), and content generated while the game runs, which also needs a description of your guardrails. AI used
  only as a work tool needs no entry. Some answers cannot be edited after approval.
- **itch.io** may delist asset, soundtrack, comic and book pages that use generative AI and do not disclose it.

**Steam, first upload**

1. Add every depot to the Developer Comp package and the store package, or nobody owns the files.
2. Publish the app's configuration in the admin site, or the upload fails with "Failed to get application info".
3. In the upload scripts: every local path exists, folders end in a wildcard, no depot is empty.
4. Upload to a beta branch. A script cannot set the default branch live.
5. On macOS, point the launch option at `Game.app`, not at the binary inside, or it runs as Intel on Apple Silicon.
6. Leave out Unity's `*_BurstDebugInformation_DoNotShip` and `*_BackUpThisFolder_ButDontShipItWithYourGame` folders.

Unity with LZ4 compression: a small patch can make Steam download most of the data again. Use Default compression.

**Check:** install the beta branch on each listed system, press Steam's Play button and play 5 minutes, as review does.
Build twice with one small change and compare file hashes.

**itch.io, web build**

| Rule | Value |
|---|---|
| Files | at most 1,000 |
| Size | 500 MB unpacked, 200 MB per file |
| Path length | 240 characters |

- `index.html` at the root of the upload. File names are case sensitive.
- The game is served from a subfolder: paths that start with `/` break. A folder URL returns 403. Calls to other domains must
  use HTTPS.
- Set the page's Kind to HTML **and** mark the upload as played in the browser. The channel name does neither.
- Unity Web compresses only release builds. Brotli needs HTTPS and the header `Content-Encoding: br`.
- **Check:** serve the build from a subfolder on a case-sensitive server. In the browser's Network tab, confirm the encoding.

[Sources, one by one](../sources/README.md)
