#!/usr/bin/env bash
# Bootstrap installer for Tableau Developer Agent (macOS / Linux)
#
# Local usage (inside cloned repo):
#   ./install.sh                              # defaults to: --global --target copilot
#   ./install.sh --global --target all
#   ./install.sh --project ~/Projects/SalesDashboard --target copilot
#
# Remote one-liner (installs globally for VS Code GitHub Copilot):
#   bash <(curl -fsSL https://raw.githubusercontent.com/sdik4653/tableau-developer-agent/main/install.sh)
set -euo pipefail

ARGS=("$@")
if [ ${#ARGS[@]} -eq 0 ]; then
  ARGS=(--global --target copilot)
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" 2>/dev/null && pwd || pwd)"

if [ -f "${SCRIPT_DIR}/install.py" ]; then
  exec python3 "${SCRIPT_DIR}/install.py" "${ARGS[@]}"
fi

REPO_SLUG="${TABLEAU_AGENT_REPO:-sdik4653/tableau-developer-agent}"
if [ -z "${REPO_SLUG}" ]; then
  echo "Error: install.py not found locally and TABLEAU_AGENT_REPO is not set." >&2
  echo "Set TABLEAU_AGENT_REPO='owner/repo' or clone the repository first." >&2
  exit 1
fi

TMP_DIR="$(mktemp -d)"
trap 'rm -rf "${TMP_DIR}"' EXIT
echo "Downloading ${REPO_SLUG}..."
git clone --depth 1 "https://github.com/${REPO_SLUG}.git" "${TMP_DIR}/repo" >/dev/null
python3 "${TMP_DIR}/repo/install.py" "${ARGS[@]}"
