# Set up a development copy

You need Python 3.11 or later, [uv](https://docs.astral.sh/uv/) and git.

```bash
git clone --recurse-submodules https://github.com/rotprods/gamedev-agent-kit.git
cd gamedev-agent-kit
uv sync --all-extras --dev
bash scripts/ci_local.sh
```

If you cloned without submodules:

```bash
git submodule update --init --depth 1
```

| Command | What it does |
|---|---|
| `bash scripts/ci_local.sh` | every check |
| `bash scripts/install_local_ci_hook.sh` | writes the documents before each commit and runs every check before each push |
| `bash lab/room-kit/tools/gate.sh` | the C++ example. It needs a C++20 compiler, `perl` and `timeout`, and is not part of `ci_local.sh` |
| `uv run pytest` | the Python tests |
| `python3 scripts/validate_all.py` | names, paths and skills |
| `python3 scripts/extract_tools.py` | writes the registry again |
| `python3 scripts/sync_docs.py` | writes the indexes and numbers of the documents |
| `python3 scripts/mcp_status.py` | which editors are listening |
| `python3 scripts/check_public.py` | private things in the files and in the commits that are not pushed yet |
