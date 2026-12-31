#!/usr/bin/env bash
# Every check that CI runs. Usage, from the repository root: bash scripts/ci_local.sh
# Needs uv and the submodules (git submodule update --init).
set -euo pipefail
cd "$(dirname "$0")/.."
# A push from a git worktree passes its own GIT_DIR on, and the tests that make a repository would use it
unset $(git rev-parse --local-env-vars)

step() {
  echo
  echo "=== $1"
  shift
  "$@"
}

step "Lint" uv run --extra dev ruff check .
step "Format" uv run --extra dev ruff format --check lab scripts tests
step "Tests" uv run --extra dev pytest -q
step "Registry is up to date" python3 scripts/extract_tools.py --check
step "Documents are in sync" python3 scripts/sync_docs.py --check
step "Pages of the sources" python3 lab/source-study/study.py pages --check
step "Names, paths and skills" python3 scripts/validate_all.py --strict
step "Graphs" python3 lab/graph/VALIDATOR.py lab/graph/graph_complete.json lab/graph/graph_master.json
step "Nothing private" python3 scripts/check_public.py
step "Policies" python3 scripts/policy_guard.py check
step "Documentation" uv run --extra docs mkdocs build --strict --quiet --site-dir "$(mktemp -d)"

echo
echo "All checks passed"
