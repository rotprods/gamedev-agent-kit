#!/usr/bin/env bash
# Install two hooks in this copy of the repository:
#   pre-commit  writes the generated parts of the documents (scripts/sync_docs.py)
#   pre-push    looks for private things in what is sent (scripts/check_public.py), then runs every check
#               (scripts/ci_local.sh)
# Usage (repo root): bash scripts/install_local_ci_hook.sh
set -eu
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "${ROOT}"

HOOK_DIR="$(git rev-parse --git-common-dir)/hooks"
case "${HOOK_DIR}" in
  /*) ;;
  *) HOOK_DIR="${ROOT}/${HOOK_DIR}" ;;
esac

# With core.hooksPath set, git runs the hooks of that folder and ignores the ones of the repository.
USED="$(git rev-parse --git-path hooks)"
case "${USED}" in
  /*) ;;
  *) USED="${ROOT}/${USED}" ;;
esac
if [ "${USED%/}" != "${HOOK_DIR%/}" ]; then
  echo "Nothing installed: your git runs the hooks in ${USED}, so hooks put here would never run." >&2
  echo "Run these yourself, or call them from the hooks in that folder:" >&2
  echo "  before each commit  python3 scripts/sync_docs.py" >&2
  echo "  before each push    python3 scripts/check_public.py --pre-push "$1", and bash scripts/ci_local.sh" >&2
  exit 1
fi

MARK="Installed by scripts/install_local_ci_hook.sh"
mkdir -p "${HOOK_DIR}"

# Reads the body of the hook from standard input. Never replaces a hook made by something else.
install_hook() {
  local hook="${HOOK_DIR}/$1"
  if [ -e "${hook}" ] && ! grep -q "${MARK}" "${hook}"; then
    echo "Skipped ${hook}: another tool made it. Add this to it: $2" >&2
    cat > /dev/null
    return
  fi
  { printf '#!/usr/bin/env bash\n# %s\n' "${MARK}"; cat; } > "${hook}"
  chmod +x "${hook}"
  echo "Installed ${hook}: $2"
}

install_hook pre-commit "python3 scripts/sync_docs.py" << 'EOF'
set -eu
cd "$(git rev-parse --show-toplevel)"
before="$(git diff | git hash-object --stdin)"
python3 scripts/sync_docs.py
if [ "$(git diff | git hash-object --stdin)" != "${before}" ]; then
  echo "The documents were updated. Add them and commit again." >&2
  exit 1
fi
EOF

install_hook pre-push "python3 scripts/check_public.py --pre-push, then bash scripts/ci_local.sh" << 'EOF'
set -eu
cd "$(git rev-parse --show-toplevel)"
# git tells on standard input what it is about to send. That can be another branch than the one in the folder.
python3 scripts/check_public.py --pre-push "$1"
exec bash scripts/ci_local.sh < /dev/null
EOF
