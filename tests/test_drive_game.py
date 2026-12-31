"""The browser game driver, on a good game and planted faults. Needs node and Playwright."""

import json
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / ".claude/skills/playtest-probe/scripts/drive_game.cjs"
NODE = shutil.which("node")
PROBE = 'require("fs").accessSync(require("playwright").chromium.executablePath())'
if not NODE or subprocess.run([NODE, "-e", PROBE], capture_output=True).returncode:
    pytest.skip("node, Playwright or its Chromium is missing", allow_module_level=True)

# Each fault is one change of this good game. Markers: the line that is replaced.
GAME = """<!doctype html><body style="margin:0"><canvas width=320 height=180></canvas><script>
const g = document.querySelector("canvas").getContext("2d");
const audio = new AudioContext();
window.__game = { x: 40, y: 90, t: 0, coin: Math.random() };
const held = {};
addEventListener("keydown", e => { held[e.code] = true; audio.resume(); /*DOWN*/ });
addEventListener("keyup", e => { held[e.code] = false; });
function frame() {
  const s = window.__game;
  s.t++;
  if (held.ArrowRight) s.x += 2; /*RIGHT*/
  if (held.ArrowDown) s.y += 1; /*SECOND*/
  g.fillStyle = "#123"; g.fillRect(0, 0, 320, 180);
  g.fillStyle = "#fc0"; g.fillRect(s.x, s.y, 12, 12);
  g.fillStyle = "#fff"; g.fillRect((s.t * 3) % 320, 5, 4, 4); /*CLOUD*/
  g.fillRect(s.coin * 300, 160, 6, 6);
  requestAnimationFrame(frame); /*LOOP*/
}
requestAnimationFrame(frame);
</script>"""

# document.timeline runs on the real clock, which the driver does not own.
UNOWNED = 'g.fillStyle="#fff"; g.fillRect((document.timeline.currentTime * 7) % 300, 5, 4, 4);'

# Sound started before any key, and never woken after one: the browser keeps it silent.
PLAYED = "const o = audio.createOscillator(); o.connect(audio.destination); o.start(); "

STEPS = [{"wait": 20}] + [{"key": "ArrowRight", "frames": 20}, {"wait": 10}] * 3


def drive(tmp_path, html, steps=None, plan=None, args=()):
    game = tmp_path / "game.html"
    game.write_text(html)
    plan_file = tmp_path / "plan.json"
    if plan is None:
        plan = {"size": [320, 180], "every": 20, "steps": steps or STEPS}
    plan_file.write_text(plan if isinstance(plan, str) else json.dumps(plan))
    out = tmp_path / "out"
    done = subprocess.run(
        [NODE, str(SCRIPT), str(game), str(plan_file), "-o", str(out), *args],
        capture_output=True,
        text=True,
        timeout=50,
    )
    text = done.stdout + done.stderr
    assert "\n    at " not in done.stderr, text
    return done.returncode, text, out


def faulty(marker, code):
    assert marker in GAME
    line = next(line for line in GAME.splitlines() if marker in line)
    return GAME.replace(line, code)


def test_the_good_game_passes_and_leaves_pictures(tmp_path):
    code, text, out = drive(tmp_path, GAME)
    assert code == 0, text
    assert "FAULT" not in text
    assert len(list(out.glob("*.png"))) >= len(STEPS)
    report = json.loads((out / "report.json").read_text())
    assert report["faults"] == [] and report["steps"][-1]["state"]["x"] > 40


@pytest.mark.parametrize(
    ("html", "word"),
    [
        (faulty("/*DOWN*/", 'addEventListener("keydown", e => {});'), "dead controls"),
        (faulty("/*RIGHT*/", "  if (held.ArrowRight && s.t > 25) nope();"), "page error"),
        (faulty("/*LOOP*/", ""), "frozen"),
        (GAME.replace("#fc0", "#000").replace("#123", "#000").replace("#fff", "#000"), "blank"),
        (faulty("/*CLOUD*/", UNOWNED), "not repeatable"),
        (faulty("/*RIGHT*/", ""), "dead controls"),
        (GAME.replace("audio.resume();", "").replace("const held", PLAYED + "const held"), "audio"),
    ],
    ids=["no listener", "error", "frozen", "black", "random", "ignored key", "silent"],
)
def test_each_planted_fault_is_found(tmp_path, html, word):
    code, text, _ = drive(tmp_path, html)
    assert code == 1, text
    assert word in text.lower()


def test_keys_that_only_reach_the_state_are_not_an_answer(tmp_path):
    """A state that echoes the input looks alive while the picture never answers."""
    html = faulty("/*RIGHT*/", "  if (held.ArrowRight) s.pressed = (s.pressed || 0) + 1;")
    code, text, _ = drive(tmp_path, html)
    assert code == 1 and "never the picture" in text


def test_one_dead_key_is_named_although_another_works(tmp_path):
    html = faulty("/*SECOND*/", "")
    steps = [{"wait": 10}, {"key": "ArrowRight", "frames": 20}, {"key": "ArrowDown", "frames": 20}]
    code, text, _ = drive(tmp_path, html, steps)
    assert code == 1 and "key ArrowDown" in text and "key ArrowRight" not in text.split("FAULT")[1]


@pytest.mark.parametrize("dead", [True, False])
def test_a_key_that_only_starts_the_game_as_any_key_does_is_dead(tmp_path, dead):
    """Without the first key the game starts later, so the two runs differ although the key is dead."""
    html = GAME.replace(
        "const s = window.__game;", "const s = window.__game; if (!s.on) return again();"
    )
    html = html.replace("/*DOWN*/", "window.__game.on = true;")
    html = html.replace(
        "function frame() {",
        "const again = () => requestAnimationFrame(frame);\nfunction frame() {",
    )
    if dead:
        html = html.replace("if (held.ArrowRight) s.x += 2;", "")
    steps = [{"wait": 10}, {"key": "ArrowRight", "frames": 20}, {"key": "ArrowDown", "frames": 20}]
    code, text, _ = drive(tmp_path, html, steps)
    assert code == int(dead), text
    assert ("key ArrowRight" in text.partition("FAULT")[2]) == dead, text


def test_a_page_that_scrolls_does_not_make_a_dead_key_answer(tmp_path):
    """Arrow keys scroll a tall page, on the real clock. That is the browser, not the game."""
    html = faulty("/*SECOND*/", "") + "<div style='height:900px;background:#eee'></div>"
    steps = [{"wait": 10}, {"key": "ArrowDown", "frames": 30}]
    for _ in range(2):
        code, text, _out = drive(tmp_path, html, steps)
        assert code == 1 and "changes nothing" in text and "not repeatable" not in text, text


def test_a_state_that_stands_still_after_three_inputs_is_found(tmp_path):
    """The picture answers, the game does not move on. The clock in the state does not count."""
    html = faulty("/*RIGHT*/", "  g.canvas.style.opacity = held.ArrowRight ? 0.5 : 1;")
    code, text, _ = drive(tmp_path, html)
    assert code == 1 and "state did not change" in text


def test_a_turn_based_game_that_stands_still_is_not_frozen(tmp_path):
    html = """<!doctype html><body style="background:#222;color:#fff"><h1 id=n>0</h1><script>
    window.__game = { n: 0 };
    addEventListener("keydown", () => { document.getElementById("n").textContent = ++__game.n; });
    </script>"""
    code, text, _ = drive(tmp_path, html)
    assert code == 0, text


def test_a_short_flash_that_is_over_before_the_step_ends_counts(tmp_path):
    html = faulty("/*DOWN*/", 'addEventListener("keydown", e => { held.n = 4; audio.resume(); });')
    html = html.replace(
        "if (held.ArrowRight) s.x += 2; /*RIGHT*/",
        "if (held.n > 0) { held.n--; g.canvas.style.opacity = 0.3; }"
        " else g.canvas.style.opacity = 1;",
    )
    steps = [{"wait": 10}, {"key": "Space", "frames": 30}]
    code, text, _ = drive(tmp_path, html, steps)
    assert code == 0, text


def test_a_tiny_player_on_a_dark_screen_is_not_blank(tmp_path):
    html = GAME.replace("#123", "#000").replace("s.y, 12, 12", "s.y, 6, 6")
    html = html.replace("g.fillRect(s.coin * 300, 160, 6, 6);", "").replace("/*CLOUD*/", "")
    code, text, _ = drive(tmp_path, html)
    assert code == 0, text


def test_timers_and_dates_follow_the_owned_clock(tmp_path):
    """A game on setInterval and Date gives the same run twice."""
    html = faulty("/*LOOP*/", "").replace(
        "requestAnimationFrame(frame);\n</script>",
        "setInterval(() => { window.__game.now = Date.now() + performance.now();"
        " window.__game.d = new Date().getTime(); frame(); }, 20);\n</script>",
    )
    code, text, _ = drive(tmp_path, html)
    assert code == 0, text


def test_an_endless_loop_ends_the_run(tmp_path):
    html = faulty("/*RIGHT*/", "  if (held.ArrowRight) for (;;) {}")
    code, text, _ = drive(tmp_path, html, args=["--timeout", "4"])
    assert code == 1 and "hung" in text


@pytest.mark.parametrize(
    "plan",
    [
        "",
        "not json",
        "[]",
        {"steps": []},
        {"steps": [{"wait": 10}]},
        {"steps": [{"key": "ArrowRight", "frames": "10"}]},
        {"steps": [{"key": "ArrowRight", "frame": 10}]},
        {"steps": [{"key": "NoSuchKey", "frames": 10}]},
        {"steps": [{"key": "a", "frames": 1e12}]},
        {"steps": [{"click": [1], "frames": 5}]},
        {"size": [0, 0], "steps": [{"key": "a", "frames": 5}]},
        {"steps": [{"wait": 10, "frames": 500}, {"key": "a", "frames": 5}]},
    ],
)
def test_a_wrong_plan_is_refused_with_a_message(tmp_path, plan):
    code, text, _ = drive(tmp_path, GAME, plan=plan)
    assert code == 2 and text.strip(), text


def test_a_missing_game_and_a_missing_state_are_wrong_use(tmp_path):
    done = subprocess.run(
        [NODE, str(SCRIPT), str(tmp_path / "no.html"), str(tmp_path / "no.json")],
        capture_output=True,
        text=True,
    )
    assert done.returncode == 2
    code, text, _ = drive(tmp_path, GAME, args=["--state", "window.nothing"])
    assert code == 2 and "state" in text


def test_a_key_that_reloads_the_page_is_played_through(tmp_path):
    """A restart key is normal in a game."""
    html = faulty("/*SECOND*/", "  if (held.KeyR) { held.KeyR = false; location.reload(); }")
    steps = [{"wait": 10}, {"key": "ArrowRight", "frames": 20}, {"key": "KeyR", "frames": 5}]
    code, text, _ = drive(tmp_path, html, steps)
    assert code == 0, text


def test_a_state_that_cannot_be_written_is_said(tmp_path):
    html = GAME.replace("const held = {};", "const held = {}; window.__game.me = window.__game;")
    code, text, _ = drive(tmp_path, html)
    assert code == 0 and "state cannot be read" in text, text


def test_pictures_of_an_earlier_run_do_not_stay(tmp_path):
    out = tmp_path / "out"
    out.mkdir()
    (out / "keys-99.png").write_bytes(b"old")
    (out / "mine.png").write_bytes(b"not from the driver")
    code, text, _ = drive(tmp_path, GAME)
    assert code == 0, text
    assert not (out / "keys-99.png").exists() and (out / "mine.png").exists()


def test_an_address_that_cannot_be_reached_is_named_before_the_faults(tmp_path):
    """A module from a CDN that is down: no HTTP answer at all, and the game never starts."""
    address = "http://127.0.0.1:1/x.js"
    html = f'<body>loading<script type="module">import "{address}";</script>'
    code, text, _ = drive(tmp_path, html)
    assert code == 1 and f"did not load: {address}" in text, text
    assert text.index("did not load") < text.index("FAULT")


def test_a_state_that_appears_after_a_click_is_not_called_moving(tmp_path):
    html = """<!doctype html><body style="margin:0"><button id=b style="width:320px;height:90px">
    Play</button><p id=p>title</p><script>
    b.onclick = () => { window.G = { n: 0 }; p.textContent = "go"; };
    addEventListener("keydown", () => { if (window.G) p.textContent = ++G.n; });
    </script>"""
    steps = [{"wait": 10}, {"click": [100, 40]}] + [{"key": "ArrowRight", "frames": 5}] * 3
    code, text, _ = drive(tmp_path, html, steps, args=["--state", "window.G"])
    assert code == 0 and "no state at the start: standing state not assessed" in text, text
    assert "every field moves" not in text


def test_a_key_that_downloads_a_file_does_not_hang_the_run(tmp_path):
    """A save game or a picture for the player: the page stays where it is."""
    save = (
        "  if (held.KeyS) { held.KeyS = false; const a = document.createElement('a');"
        " a.href = 'data:text/plain,hi'; a.download = 'save.txt'; a.click(); }"
    )
    steps = [{"wait": 10}, {"key": "ArrowRight", "frames": 20}, {"key": "KeyS", "frames": 5}]
    steps += [{"key": "ArrowRight", "frames": 20}]
    html = faulty("/*SECOND*/", save + " s.saved = held.KeyS === false; ")
    html = html.replace("s.y, 12, 12", "s.y, 12, s.saved ? 6 : 12")
    code, text, _ = drive(tmp_path, html, steps, args=["--timeout", "6"])
    assert code == 0, text


@pytest.mark.parametrize("kind", ["Set", "Map"])
def test_a_state_kept_in_a_set_or_a_map_is_read(tmp_path, kind):
    add = "add(++n)" if kind == "Set" else "set(++n, 1)"
    html = f"""<!doctype html><body><h1 id=p>0</h1><script>
    let n = 0; window.__game = {{ level: 1, taken: new {kind}() }};
    addEventListener("keydown", () => {{ __game.taken.{add}; p.textContent = n; }});
    </script>"""
    code, text, _ = drive(tmp_path, html)
    assert code == 0, text


def test_an_empty_state_is_not_called_moving(tmp_path):
    html = GAME.replace("const held = {};", "const held = {}; const real = window.__game;")
    html = html.replace("const s = window.__game;", "const s = real; window.__game = {};")
    code, text, _ = drive(tmp_path, html)
    assert code == 0 and "every field moves" not in text and "no fields" in text, text


def test_a_sound_that_was_never_asked_for_is_a_note(tmp_path):
    """The context is made at the start; the only sound comes at the end of the game."""
    code, text, _ = drive(tmp_path, GAME.replace("audio.resume();", ""))
    assert code == 0 and "no sound was asked for" in text, text


def test_no_time_at_all_is_wrong_use(tmp_path):
    code, text, _ = drive(tmp_path, GAME, args=["--timeout", "0"])
    assert code == 2 and "--timeout" in text


def test_a_file_that_a_key_asks_for_arrives_at_the_same_frame_each_time(tmp_path):
    """The next room comes with fetch. The answer comes on the real clock, the frames do not."""
    ask = 'held[e.code] = true; fetch("plan.json").then(r => r.json()).then(() => { s0.got = s0.t; });'
    html = GAME.replace("held[e.code] = true;", ask)
    html = html.replace("const held = {};", "const held = {}, s0 = window.__game;")
    html = html.replace(
        "g.fillRect(s.coin * 300, 160, 6, 6);", "g.fillRect(0, 160, s.got || 1, 6);"
    )
    steps = [{"wait": 5}] + [{"key": "ArrowRight", "frames": 10}] * 4
    code, text, _ = drive(tmp_path, html, plan={"size": [320, 180], "every": 1, "steps": steps})
    assert code == 0, text
