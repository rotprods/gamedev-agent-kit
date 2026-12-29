#!/usr/bin/env bash
# Install a repo-local pre-push hook that runs scripts/ci_local.sh.
# Usage (repo root): bash scripts/install_local_ci_hook.sh
set -eu
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "${ROOT}"

HOOK_DIR="$(git rev-parse --git-common-dir)/hooks"
case "${HOOK_DIR}" in
  /*) ;;
  *) HOOK_DIR="${ROOT}/${HOOK_DIR}" ;;
esac
HOOK="${HOOK_DIR}/pre-push"
mkdir -p "${HOOK_DIR}"

cat > "${HOOK}" << 'EOF'
#!/usr/bin/env bash
# Installed by scripts/install_local_ci_hook.sh — abort push if local CI fails.
set -eu
ROOT="$(git rev-parse --show-toplevel)"
cd "${ROOT}"
exec bash scripts/ci_local.sh
EOF

chmod +x "${HOOK}"
echo "Installed pre-push hook -> ${HOOK}"
echo "It runs: bash scripts/ci_local.sh"
