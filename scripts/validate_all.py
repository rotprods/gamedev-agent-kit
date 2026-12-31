#!/usr/bin/env python3
"""Check that everything this repository says about tools is true.

Compares the graphs, connectors, documentation and skills with docs/tool_registry.json,
which scripts/extract_tools.py builds from the pinned submodules.

Usage:
  python3 scripts/validate_all.py            # print problems, exit 0
  python3 scripts/validate_all.py --strict   # exit 1 if there is any problem
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from functools import cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUBLIC = "https://github.com/rotprods/gamedev-agent-kit"

GRAPH_TO_DIR = {
    "unity-coplaydev": "mcp-unity",
    "unity-ivanmurzak": "mcp-unity-ivan",
    "unreal-engine-mcp": "mcp-unreal",
    "blender-mcp": "mcp-blender",
    "houdini-mcp": "mcp-houdini",
    "davinci-resolve-mcp": "mcp-davinci-resolve",
    "godot-mcp": "mcp-godot",
    "img2threejs": "mcp-img2threejs",
}

DOC_GLOBS = (
    "README*.md",
    "CHANGELOG.md",
    "ROADMAP.md",
    "CONTRIBUTING.md",
    "lab/README.md",
    "SECURITY.md",
    "plugins/**/*.md",
    "CLAUDE.md",
    "AGENTS.md",
    "lab/bridges/**/*.md",
    "lab/graph/*.md",
    "lab/planner/*.md",
    "lab/room-kit/*.md",
    "docs/**/*.md",
    "learnings/**/*.md",
    ".claude/skills/**/*.md",
    "templates/**/*.md",
)

# Names in backticks that look like tools and are not: parameters, connector commands,
# files and names from other products. Add to this list only what you have checked.
NOT_TOOLS = {
    # Settings and fields named in the guides of lab/guide-tests
    "set_intensity",
    "set_state",
    "class_name",
    "exclude_filter",
    "include_filter",
    "action_add_event",
    "action_erase_events",
    "physical_keycode",
    "floor_max_angle",
    "double_vowels",
    "expansion_ratio",
    "fake_bidi",
    "layout_direction",
    "replace_with_accents",
    "skip_placeholders",
    "max_neighbors",
    "neighbor_distance",
    "cache_keep",
    "event_id",
    "http_retry",
    "push_error",
    "session_id",
    "use_xr",
    # names inside other programs and letters of formulas, in the guides that come from reading their code
    "asset_source", "bone_0", "bone_1", "chunk_mask_mode", "cos_tilt", "d_near", "deserialize_from_dict",
    "displacement_method", "firing_hz", "game_engine", "generate_from_tokens", "generate_music", "grip_y", "height_cm",
    "matrix_world", "max_num_expanded_coords", "n_y", "p_freq_limit", "reference_audio", "repaint_latent_crossfade_frames",
    "repaint_mode", "repaint_strength", "rest_load", "retake_seed", "retake_variance", "scale_z", "skin_mhmat",
    "amount_mm", "get_var", "r_drawn", "replication_config", "set_multiplayer_authority", "str_to_var",
    "slip_angle", "sound_vol", "to_glb", "vertex_color_use_as_albedo", "w_i",
    # parameters
    "animation_type", "clip_ids", "dry_run", "render_path", "source_path", "output_folder",
    "target_size", "max_size", "scene_path", "input_index", "run_over", "job_id", "ai_training",
    # connector methods and commands of this repository
    "convert_material", "translate_script", "forge_to_blender", "unity_capture_to_resolve",
    "resolve_render_to_unity", "build_trailer_pipeline", "route_tool_call", "translate_concept", "osm_id",
    "source_tool", "graph_complete", "graph_master",
    # parameters of Houdini nodes, Godot files, Unity tool groups and a Poly Haven asset
    "clip_infos", "job_ids", "target_dir", "require_temp_target", "allow_render", "parent_class",
    "parent_path", "input_node", "vex_code", "component_type", "static_mesh", "simulate_physics",
    "wait_timeout", "object_count",
    "node_type", "load_steps", "asset_gen", "scripting_ext", "concrete_floor_painted",
    # the hosted Unreal server, named to say that it is a different product
    "bp_create", "scene_query",
    # the offline DaVinci Resolve server, which the registry does not cover
    "offline_ref", "color_trace", "audio_plan", "project_read", "project_db",
    # parameters, keys and names of other projects that the guides explain
    "area_weight", "decimation_target", "ef_dora", "em_alex", "em_santa", "enable_normalization",
    "execute_python", "flash_attn", "from_port", "hide_render", "inference_steps", "loop_offset",
    "max_polyphony", "no_touch", "nor_gl", "normal_tex", "normalization_type", "p_env_attack",
    "p_env_decay", "p_env_sustain", "random_pitch", "random_volume_offset_db",
    "repaint_wav_crossfade_sec", "run_script", "rusted_metal", "safety_checks", "sample_rate",
    "sample_size", "save_file", "ssao_light_affect", "step_grass", "texture_size", "to_port",
    "use_random_seed", "use_temperature", "verified_answers",
}  # fmt: skip

# Tools that upstream removed. Only these pages may name them, to say what to use instead.
REMOVED_TOOLS = {
    "get_viewport_screenshot": {".claude/skills/blender-mcp/SKILL.md"},
    "scene-create": {".claude/skills/unity-ivan-mcp/SKILL.md"},
    "gameobject-find": {".claude/skills/unity-ivan-mcp/SKILL.md"},
    "console-get-logs": {".claude/skills/unity-ivan-mcp/SKILL.md"},
}

IDENT = re.compile(r"`([a-z][a-z0-9]*(?:[_-][a-z0-9]+)+)`")
TOOL_WITH_ACTIONS = re.compile(r"`([a-z0-9_]+)` \((`[^)]+`)\)")
KEBAB_TOOL_PREFIX = re.compile(
    r"^(assets|gameobject|scene|script|package|object|screenshot|tests|console|editor|reflection"
    r"|type|profiler)-"
)


def load(path: str) -> dict:
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


REGISTRY = load("docs/tool_registry.json")["mcps"]
TOOLS = {d: {t["name"]: t["source"] for t in m["tools"]} for d, m in REGISTRY.items()}
ALL_TOOLS = {name for tools in TOOLS.values() for name in tools}


@cache
def source_of(tool: str) -> str:
    """Source text that can hold the actions of a tool, or '' without submodules."""
    text = ""
    for directory, tools in TOOLS.items():
        if tool not in tools:
            continue
        path = ROOT / "upstream" / directory / tools[tool].rsplit(":", 1)[0]
        if path.is_file():
            text += path.read_text(encoding="utf-8", errors="ignore")
            if "davinci" in path.as_posix():
                for extra in path.parent.rglob("*.py"):
                    text += extra.read_text(encoding="utf-8", errors="ignore")
    return text


def bad_action(tool: str, action: str) -> bool:
    source = source_of(tool)
    return bool(source) and not re.search(rf"""["']{re.escape(action)}["']""", source)


def check_graphs() -> list[str]:
    problems = []
    for node in load("lab/graph/graph_complete.json")["mcp_nodes"]:
        directory = GRAPH_TO_DIR.get(node["id"])
        if not directory:
            continue
        listed, real = set(node.get("tools_list", [])), set(TOOLS[directory])
        problems += [f"graph_complete: {node['id']}: no tool '{t}'" for t in sorted(listed - real)]
        problems += [f"graph_complete: {node['id']}: missing '{t}'" for t in sorted(real - listed)]
        if node.get("tools") != len(real):
            problems.append(
                f"graph_complete: {node['id']}: count {node.get('tools')}, not {len(real)}"
            )
    for node in load("lab/graph/graph_master.json")["nodes"]:
        if node["type"] == "tool" and node.get("source_tool") not in TOOLS[f"mcp-{node['mcp']}"]:
            problems.append(f"graph_master: {node['id']}: source_tool is not a real tool")
    return problems


def check_connectors() -> list[str]:
    problems = []
    for path in sorted((ROOT / "lab" / "bridges").glob("*/connector.py")):
        text, name = path.read_text(encoding="utf-8"), path.relative_to(ROOT)
        used = [(t, None) for t in re.findall(r'"tool": "([^"]+)"', text)]
        used += re.findall(r'"tool": "([^"]+)",\s*"action": "([^"]+)"', text)
        used += re.findall(r'"([a-z_]+):([a-z_]+)"', text)
        for tool, action in used:
            if tool not in ALL_TOOLS:
                problems.append(f"{name}: no tool '{tool}'")
            elif action and bad_action(tool, action):
                problems.append(f"{name}: '{tool}' has no action '{action}'")
    return problems


def check_docs() -> list[str]:
    problems = []
    for path in sorted({p for g in DOC_GLOBS for p in ROOT.glob(g)}):
        name = path.relative_to(ROOT).as_posix()
        # A page in docs/sources uses the names of the project that it is about
        if name == "docs/TOOL_REGISTRY.md" or name.startswith("docs/sources/"):
            continue
        text = re.sub(r"```.*?```", "", path.read_text(encoding="utf-8"), flags=re.S)
        actions = set()
        for tool, listed in TOOL_WITH_ACTIONS.findall(text):
            if tool in ALL_TOOLS:
                for action in re.findall(r"`([a-z_]+)`", listed):
                    actions.add(action)
                    if bad_action(tool, action):
                        problems.append(f"{name}: '{tool}' has no action '{action}'")
        # Rows that end in | `tool` | `action`, `action` |
        for tool, listed in re.findall(r"\| `(\w+)` \| (`[^|]+`) \|$", text, flags=re.M):
            if tool in ALL_TOOLS:
                for action in re.findall(r"`([a-z_]+)`", listed):
                    if action in ALL_TOOLS:
                        continue
                    actions.add(action)
                    if bad_action(tool, action):
                        problems.append(f"{name}: '{tool}' has no action '{action}'")
        for word in sorted(set(IDENT.findall(text))):
            if "-" in word and not KEBAB_TOOL_PREFIX.match(word):
                continue
            if name in REMOVED_TOOLS.get(word, ()):
                continue
            if word not in ALL_TOOLS | NOT_TOOLS | actions:
                problems.append(f"{name}: '{word}' is not a tool")
    return problems


def check_skills() -> list[str]:
    problems, names = [], set()
    folder = ROOT / ".claude" / "skills"
    for directory in sorted(p for p in folder.iterdir() if p.is_dir()):
        names.add(directory.name)
        path = directory / "SKILL.md"
        if not path.is_file():
            problems.append(f"skill {directory.name}: no SKILL.md")
            continue
        text = path.read_text(encoding="utf-8")
        head = re.match(r"---\nname: ([a-z0-9-]+)\ndescription: (.+)\n---\n", text)
        if not head:
            problems.append(f"skill {directory.name}: frontmatter must be name, then description")
            continue
        if head[1] != directory.name:
            problems.append(f"skill {directory.name}: name is '{head[1]}'")
        if not head[2].startswith("Use when") or len(head[2]) > 1024:
            problems.append(f"skill {directory.name}: description must start with 'Use when'")
    for path in sorted({p for g in DOC_GLOBS for p in ROOT.glob(g)}):
        for name in re.findall(r"\bskill `([a-z0-9-]+)`", path.read_text(encoding="utf-8")):
            if name not in names:
                problems.append(f"{path.relative_to(ROOT)}: no skill '{name}'")
    if not names:
        problems.append("no skills found in .claude/skills")
    return problems


def check_paths() -> list[str]:
    """Paths in backticks and relative links must exist."""
    problems = []
    roots = ("lab/bridges/", "scripts/", "lab/graph/", "docs/", "templates/",
             "policies/", ".claude/", "lab/planner/", "lab/room-kit/", "upstream/", "plugins/", "learnings/")  # fmt: skip
    for path in sorted({p for g in DOC_GLOBS for p in ROOT.glob(g)}):
        name, text = path.relative_to(ROOT).as_posix(), path.read_text(encoding="utf-8")
        # A page in docs/sources names files of the project that it is about, not of this one
        theirs = name.startswith("docs/sources/")
        for ref in [] if theirs else re.findall(r"`([^`\s]+/[^`\s]*)`", text):
            clean = re.sub(r":\d+$", "", ref)
            if not ref.startswith(roots) or re.search(r"[<>*{]", ref):
                continue
            submodule = "/".join(clean.split("/")[:2])
            if submodule.startswith("upstream/mcp-") and not any((ROOT / submodule).glob("*")):
                continue  # submodule not checked out
            if not (ROOT / clean).exists():
                problems.append(f"{name}: path '{ref}' does not exist")
        for ref in re.findall(r"\]\((?!https?:|#|mailto:)([^)#\s]+)", text):
            if not (path.parent / ref).exists():
                problems.append(f"{name}: link '{ref}' is broken")
        # Pages in docs/ link to the rest of the repository with its public address.
        for ref in re.findall(rf"{re.escape(PUBLIC)}/(?:blob|tree)/main/([^)#\s]+)", text):
            if not (ROOT / ref).exists():
                problems.append(f"{name}: link to '{ref}' on GitHub is broken")
    return problems


def check_readmes() -> list[str]:
    wanted = [
        d / "README.md"
        for parent in ("lab/bridges", "docs/pipelines")
        for d in sorted((ROOT / parent).iterdir())
        if d.is_dir() and not d.name.startswith("_")
    ]
    wanted += [ROOT / n for n in ("README.md", "LICENSE", "CONTRIBUTING.md", "SECURITY.md")]
    return [f"{p.relative_to(ROOT)} is missing" for p in wanted if not p.is_file()]


CHECKS = (
    ("Graphs list the real tools", check_graphs),
    ("Connectors call real tools and actions", check_connectors),
    ("Documentation names real tools and actions", check_docs),
    ("Skills are well formed", check_skills),
    ("Paths and links exist", check_paths),
    ("Required files are present", check_readmes),
)


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--strict", action="store_true", help="exit 1 if there is any problem")
    args = parser.parse_args()
    total = 0
    for title, check in CHECKS:
        problems = check()
        total += len(problems)
        print(f"[{'FAIL' if problems else 'PASS'}] {title}")
        for problem in problems:
            print(f"    {problem}")
    print(f"\n{total} problems" if total else "\nAll checks passed")
    return 1 if total and args.strict else 0


if __name__ == "__main__":
    sys.exit(main())
