#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
VENV_DIR="${REPO_ROOT}/.venv"
LOCAL_UV="${REPO_ROOT}/.tools/bin/uv"

find_uv() {
  if [[ -n "${UV_BIN:-}" ]]; then
    printf '%s\n' "${UV_BIN}"
  elif command -v uv >/dev/null 2>&1; then
    command -v uv
  elif [[ -x "${LOCAL_UV}" ]]; then
    printf '%s\n' "${LOCAL_UV}"
  else
    return 1
  fi
}

install_local_uv() {
  mkdir -p "$(dirname "${LOCAL_UV}")"
  if command -v curl >/dev/null 2>&1; then
    curl -LsSf https://astral.sh/uv/install.sh \
      | env UV_INSTALL_DIR="$(dirname "${LOCAL_UV}")" INSTALLER_NO_MODIFY_PATH=1 sh
  elif command -v wget >/dev/null 2>&1; then
    wget -qO- https://astral.sh/uv/install.sh \
      | env UV_INSTALL_DIR="$(dirname "${LOCAL_UV}")" INSTALLER_NO_MODIFY_PATH=1 sh
  else
    echo "curl or wget is required to install uv automatically." >&2
    exit 1
  fi
}

if ! UV="$(find_uv)"; then
  if [[ "${INSTALL_UV:-0}" == "1" ]]; then
    install_local_uv
    UV="$(find_uv)"
  else
    cat >&2 <<'EOF'
uv is required to manage this project's Python environment.

Install uv first, or rerun with:

  INSTALL_UV=1 bash scripts/bootstrap_env.sh

This installs uv into .tools/bin/ for this repository without modifying shell profiles.
EOF
    exit 1
  fi
fi

if [[ -f "${REPO_ROOT}/uv.lock" ]]; then
  "${UV}" sync --project "${REPO_ROOT}" --locked
else
  "${UV}" sync --project "${REPO_ROOT}"
fi

VENV_PYTHON="${VENV_DIR}/bin/python"
"${VENV_PYTHON}" - <<'PY'
import pandas
import sklearn
import yaml
import agentic_tabular_ml

print("Environment ready:")
print(f"- pandas {pandas.__version__}")
print(f"- scikit-learn {sklearn.__version__}")
print(f"- PyYAML {yaml.__version__}")
print(f"- agentic_tabular_ml {agentic_tabular_ml.__version__}")
PY

echo "uv: ${UV}"
echo "Use ${VENV_PYTHON} to run workflow scripts."
