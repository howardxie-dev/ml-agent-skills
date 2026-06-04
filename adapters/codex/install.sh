#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/../.." && pwd)"
WORKSPACE_ROOT="${1:-$PWD}"
TARGET_DIR="${WORKSPACE_ROOT}/.agents/skills/tabular-ml-lab"

mkdir -p "$(dirname "${TARGET_DIR}")"
rm -rf "${TARGET_DIR}"
cp -R "${REPO_ROOT}/skills/tabular-ml-lab" "${TARGET_DIR}"

echo "Installed tabular-ml-lab skill to ${TARGET_DIR}"
