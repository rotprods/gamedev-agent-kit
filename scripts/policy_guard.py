#!/usr/bin/env python3
"""
Policy guard: denies by default, reports PASS or DENY.
Usage:
  python3 scripts/policy_guard.py check
  python3 scripts/policy_guard.py allow <policy_key>
  python3 scripts/policy_guard.py mcp <mcp-name> --action runtime|install|read
  python3 scripts/policy_guard.py scan-cmd -- "<command string>"
Exit 0 = PASS, 1 = DENY, 2 = config error
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POLICIES = ROOT / "policies" / "studio_policies.json"
MCP_ALLOW = ROOT / "policies" / "mcp_allowlist.json"
NET_ALLOW = ROOT / "policies" / "network_allowlist.json"

FORBIDDEN_CMD = [
    (re.compile(r"curl\s+[^\n|]*\|\s*(ba)?sh", re.I), "curl_pipe_shell"),
    (re.compile(r"wget\s+[^\n|]*\|\s*(ba)?sh", re.I), "wget_pipe_shell"),
    (re.compile(r"\|\s*iex\b", re.I), "powershell_iex"),
    (re.compile(r"\brm\s+-rf\b"), "rm_rf"),
    (re.compile(r"git\s+push\s+.*--force"), "force_push"),
    (re.compile(r"git\s+reset\s+--hard"), "reset_hard"),
    (re.compile(r"chmod\s+-R\s+777"), "chmod_777"),
    (
        re.compile(r"npm\s+i(nstall)?(?![^\n]*--ignore-scripts)", re.I),
        "npm_install_without_ignore_scripts",
    ),
    (re.compile(r"open\s+.*\.(dmg|pkg)\b", re.I), "open_installer"),
]


def load_json(path: Path) -> dict:
    if not path.exists():
        print(f"DENY: missing policy file {path}", file=sys.stderr)
        sys.exit(2)
    return json.loads(path.read_text(encoding="utf-8"))


def env_true(name: str) -> bool:
    return os.environ.get(name, "0").strip() in ("1", "true", "TRUE", "yes", "YES")


def check_hardness() -> int:
    pol = load_json(POLICIES)
    mcp = load_json(MCP_ALLOW)
    net = load_json(NET_ALLOW)
    npmrc = ROOT / ".npmrc"
    errors: list[str] = []
    warns: list[str] = []

    if pol.get("hardness") != "MAXIMUM":
        errors.append("studio_policies.hardness != MAXIMUM")
    if not pol.get("fail_closed", False):
        errors.append("fail_closed must be true")
    if not pol.get("deny_by_default", False):
        errors.append("deny_by_default must be true")
    if mcp.get("default") != "DENY":
        errors.append("mcp_allowlist.default must be DENY")
    if net.get("default") != "DENY":
        errors.append("network_allowlist.default must be DENY")
    if not npmrc.exists():
        errors.append(".npmrc missing")
    else:
        text = npmrc.read_text(encoding="utf-8")
        if "ignore-scripts=true" not in text:
            errors.append(".npmrc must set ignore-scripts=true")

    # Env flags should default off (we only check presence of dangerous unlocks)
    for flag in pol.get("env_flags") or {}:
        if env_true(flag):
            warns.append(f"UNLOCKED: {flag}=1 (session elevated)")

    print("=== POLICY GUARD ===")
    print(f"root: {ROOT}")
    print(f"policies: v{pol.get('version')} hardness={pol.get('hardness')}")
    print(f"mcp default: {mcp.get('default')} fail_closed={mcp.get('fail_closed')}")
    print(f"network default: {net.get('default')}")
    for w in warns:
        print(f"WARN: {w}")
    if errors:
        for e in errors:
            print(f"DENY: {e}")
        print("RESULT: FAIL")
        return 1
    print("RESULT: PASS (actions are still denied by default)")
    return 0


def allow_policy(key: str) -> int:
    pol = load_json(POLICIES)
    p = (pol.get("policies") or {}).get(key)
    if not p:
        print(f"DENY: unknown policy '{key}'")
        return 1
    level = p.get("level", "gated")
    print(f"policy={key} level={level}")
    if level == "forbidden":
        print("DENY: forbidden — operator manual only")
        return 1
    if level in ("gated", "evidence_required"):
        requires = p.get("requires") or []
        # Map known env requirements
        env_map = {
            "ALLOW_ENGINE_INSTALL=1": "ALLOW_ENGINE_INSTALL",
            "ALLOW_PKG_INSTALL=1": "ALLOW_PKG_INSTALL",
            "ALLOW_MCP_MUTATE=1": "ALLOW_MCP_MUTATE",
            "ALLOW_MCP_RUN=1": "ALLOW_MCP_RUN",
        }
        missing = []
        for r in requires:
            if r in env_map and not env_true(env_map[r]):
                missing.append(env_map[r])
            if r == "operator_confirm":
                if not env_true("OPERATOR_CONFIRM"):
                    missing.append("OPERATOR_CONFIRM")
        if missing:
            print(f"DENY: missing unlocks: {', '.join(missing)}")
            return 1
        print("PASS: gated requirements satisfied (still obtain human confirm in chat)")
        return 0
    if level in ("supervised", "autonomous"):
        print(f"PASS: level={level}")
        return 0
    print(f"DENY: unhandled level {level}")
    return 1


def mcp_action(name: str, action: str) -> int:
    mcp = load_json(MCP_ALLOW)
    entries = mcp.get("entries") or {}
    # normalize
    key = name if name in entries else name.replace("_", "-")
    if key not in entries and not name.startswith("mcp-"):
        alt = f"mcp-{name}"
        key = alt if alt in entries else name
    entry = entries.get(key) or entries.get(name)
    if not entry:
        print(f"DENY: MCP '{name}' not in allowlist (fail closed)")
        return 1
    if action == "read":
        if entry.get("read_source") == "ALLOW":
            print(f"PASS: read_source ALLOW for {key}")
            return 0
        print(f"DENY: read not allowed for {key}")
        return 1
    if action == "install":
        if (
            entry.get("install") == "ALLOW"
            and env_true("ALLOW_PKG_INSTALL")
            and env_true("OPERATOR_CONFIRM")
        ):
            print(f"PASS: install ALLOW for {key}")
            return 0
        print(f"DENY: install blocked for {key} (install={entry.get('install')})")
        return 1
    if action == "runtime":
        rt = entry.get("runtime", "DENY")
        if rt == "ALLOW_SUPERVISED":
            print(f"PASS: runtime ALLOW_SUPERVISED for {key} (supervised — no elevation flags)")
            return 0
        if rt == "ALLOW" and env_true("ALLOW_MCP_RUN") and env_true("OPERATOR_CONFIRM"):
            print(f"PASS: runtime ALLOW for {key}")
            return 0
        print(
            f"DENY: runtime={rt} for {key}; need allowlist flip + ALLOW_MCP_RUN + OPERATOR_CONFIRM"
        )
        return 1
    print(f"DENY: unknown action {action}")
    return 1


def scan_cmd(cmd: str) -> int:
    denials = []
    for rx, label in FORBIDDEN_CMD:
        if rx.search(cmd):
            denials.append(label)
    # engine install patterns
    if re.search(r"brew\s+install\s+--cask\s+(unity|epic)", cmd, re.I):
        if not (env_true("ALLOW_ENGINE_INSTALL") and env_true("OPERATOR_CONFIRM")):
            denials.append("engine_install_gated")
    if denials:
        print(f"DENY: command matches {denials}")
        print(f"CMD: {cmd[:300]}")
        return 1
    print("PASS: no hard-forbidden pattern matched (still subject to other gates)")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Policy guard")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("check", help="Verify that the policy files are intact")

    p_allow = sub.add_parser("allow", help="Check if a policy key is unlocked")
    p_allow.add_argument("policy_key")

    p_mcp = sub.add_parser("mcp", help="Check MCP action")
    p_mcp.add_argument("name")
    p_mcp.add_argument("--action", choices=["runtime", "install", "read"], default="runtime")

    p_scan = sub.add_parser("scan-cmd", help="Scan a shell command for forbidden patterns")
    p_scan.add_argument("command", nargs="+")

    args = ap.parse_args()
    if args.cmd == "check":
        return check_hardness()
    if args.cmd == "allow":
        return allow_policy(args.policy_key)
    if args.cmd == "mcp":
        return mcp_action(args.name, args.action)
    if args.cmd == "scan-cmd":
        return scan_cmd(" ".join(args.command))
    return 2


if __name__ == "__main__":
    sys.exit(main())
