#!/usr/bin/env bash
# Every check that CI runs, at the same time. Usage, from the repository root:
#   bash scripts/ci_local.sh                 about 45 seconds with 4 cores
#   bash scripts/ci_local.sh --one-by-one    in order, for a small machine
# Needs uv and the submodules (git submodule update --init).
set -euo pipefail
cd "$(dirname "$0")/.."
# A push from a git worktree passes its own GIT_DIR on, and the tests that make a repository would use it
unset $(git rev-parse --local-env-vars)

# Once for all, so that the checks below do not install over each other
uv sync --quiet --all-extras
SITE="$(mktemp -d)"
trap 'rm -rf "${SITE}"' EXIT

python3 scripts/run_together.py "$@" << EOF
Lint | uv run --no-sync ruff check .
Format | uv run --no-sync ruff format --check lab scripts tests
Tests | uv run --no-sync pytest -q --ignore=tests/test_drive_game.py
Tests in a browser, 1 of 3 | uv run --no-sync pytest -q tests/test_drive_game.py --part 1/3
Tests in a browser, 2 of 3 | uv run --no-sync pytest -q tests/test_drive_game.py --part 2/3
Tests in a browser, 3 of 3 | uv run --no-sync pytest -q tests/test_drive_game.py --part 3/3
Registry is up to date | python3 scripts/extract_tools.py --check
Documents are in sync | python3 scripts/sync_docs.py --check
Pages of the sources | python3 lab/source-study/study.py pages --check
Names, paths and skills | python3 scripts/validate_all.py --strict
Graphs | python3 lab/graph/VALIDATOR.py lab/graph/graph_complete.json lab/graph/graph_master.json
Nothing private | python3 scripts/check_public.py
Policies | python3 scripts/policy_guard.py check
Documentation | uv run --no-sync mkdocs build --strict --quiet --site-dir "${SITE}"
EOF
