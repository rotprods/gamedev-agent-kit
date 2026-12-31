#!/usr/bin/env python3
"""Hook of Claude Code: tells the agent to save what it learnt BEFORE its chat is compacted.

  PostToolUse            measures the chat, and near the limit warns once for each compaction
  PreCompact             says what the summary has to keep
  SessionStart, compact  says what to read when the chat comes back

It writes nothing in the project, uses no network and blocks nothing. If it fails, it is silent.
Its counts (numbers, never text of the chat) go to the temporary folder. Change the three texts
below. settings.example.json shows how to connect it. It reads the log of the chat, which is an
inner format of Claude Code and can change: run tests/test_long_work.py of the kit after an update.
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
import tempfile
from pathlib import Path

WARN_AT = 0.85  # part of the limit
USABLE = 0.80  # careful limit until the first compaction shows the real one
BIGGEST = 400_000  # with larger windows we saw compactions near 367,000 tokens
UNKNOWN = 200_000  # window when nobody says it

SAVE = (
    "This chat is at {used} tokens and will be compacted near {limit}. Finish the step in "
    "hand. Before another long one, write what is only in this chat: decisions with the other "
    "options and the reason in DECISIONS.md; branch, what is done, what is missing, what is "
    "not tested and the next step in NEXT.md. Commit those files. Do not render, start agents "
    "or read the chat again for this. If all is written, go on."
)
KEEP = (
    "Keep in the summary: the requests and corrections of the user, word by word; what they "
    "allowed and forbade; decisions with their other options; marks of the judges and the "
    "worst defect left; what was tried and failed; measures with their source; branch, commit "
    "and what is not pushed; next step."
)
BACK = (
    "The chat was just compacted. Read only NEXT.md and DECISIONS.md before you go on. If the "
    "summary and the files disagree, look at git. Do not repeat renders or tests that are "
    "already done."
)


def state_file(session) -> Path:
    name = hashlib.sha256(str(session).encode()).hexdigest()[:16]
    return Path(tempfile.gettempdir()) / f"warn_before_compact_{name}.json"


def fresh() -> dict:
    return {"at": 0, "used": 0, "seen": [], "warned": False}


def read_log(path, state) -> dict:
    """Reads only what was added since the last time."""
    if os.path.getsize(path) < state["at"]:
        state.update(fresh())
    with open(path, "rb") as log:
        log.seek(state["at"])
        for line in log:
            if not line.endswith(b"\n"):
                break
            state["at"] += len(line)
            if b'"usage"' not in line and b"compact_boundary" not in line:
                continue
            try:
                row = json.loads(line)
            except ValueError:
                continue
            if not isinstance(row, dict) or row.get("isSidechain"):
                continue
            if row.get("subtype") == "compact_boundary":
                data = row.get("compactMetadata") or {}
                if data.get("trigger") == "auto" and data.get("preTokens"):
                    state["seen"].append(data["preTokens"])
                state["used"], state["warned"] = data.get("postTokens") or 0, False
                continue
            message = row.get("message")
            usage = message.get("usage") if isinstance(message, dict) else None
            if row.get("type") == "assistant" and isinstance(usage, dict):
                kinds = ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens")
                state["used"] = sum(usage.get(k) or 0 for k in kinds) or state["used"]
    return state


def limit(state, window) -> int:
    if state["seen"]:
        return min(state["seen"])
    return int(min(window or UNKNOWN, BIGGEST) * USABLE)


def context(event, text) -> str:
    return json.dumps({"hookSpecificOutput": {"hookEventName": event, "additionalContext": text}})


def answer(call) -> str:
    event = call.get("hook_event_name")
    if call.get("agent_id"):
        return ""  # a subagent reports to whoever started it
    if event == "PreCompact":
        return KEEP
    if event == "SessionStart":
        return context(event, BACK) if call.get("source") == "compact" else ""
    if event != "PostToolUse":
        return ""
    path = state_file(call["session_id"])
    try:
        state = {**fresh(), **json.loads(path.read_text())}
    except (OSError, ValueError):
        state = fresh()
    read_log(call["transcript_path"], state)
    top = limit(state, (call.get("context_window") or {}).get("context_window_size"))
    warn = not state["warned"] and state["used"] >= top * WARN_AT
    state["warned"] = state["warned"] or warn
    draft = path.with_suffix(f".{os.getpid()}")
    draft.write_text(json.dumps(state))
    os.replace(draft, path)
    return context(event, SAVE.format(used=state["used"], limit=top)) if warn else ""


if __name__ == "__main__":
    try:
        if text := answer(json.load(sys.stdin)):
            print(text)
    except Exception:  # a warning must never stop somebody's work
        pass
