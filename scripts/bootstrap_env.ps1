$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest

$ScriptDir = Split-Path -Parent $PSCommandPath
$RepoRoot = (Resolve-Path (Join-Path $ScriptDir "..")).Path
$VenvPython = Join-Path $RepoRoot ".venv\Scripts\python.exe"
$LocalUv = Join-Path $RepoRoot ".tools\bin\uv.exe"

function Find-Uv {
    if ($env:UV_BIN) {
        return $env:UV_BIN
    }

    $Command = Get-Command uv -ErrorAction SilentlyContinue
    if ($Command) {
        return $Command.Source
    }

    if (Test-Path $LocalUv) {
        return $LocalUv
    }

    return $null
}

function Install-LocalUv {
    $InstallDir = Split-Path -Parent $LocalUv
    New-Item -ItemType Directory -Force -Path $InstallDir | Out-Null

    $PreviousInstallDir = $env:UV_INSTALL_DIR
    $PreviousNoModifyPath = $env:INSTALLER_NO_MODIFY_PATH
    $env:UV_INSTALL_DIR = $InstallDir
    $env:INSTALLER_NO_MODIFY_PATH = "1"

    try {
        Invoke-RestMethod https://astral.sh/uv/install.ps1 | Invoke-Expression
    }
    finally {
        $env:UV_INSTALL_DIR = $PreviousInstallDir
        $env:INSTALLER_NO_MODIFY_PATH = $PreviousNoModifyPath
    }
}

$Uv = Find-Uv
if (-not $Uv) {
    if ($env:INSTALL_UV -eq "1") {
        Install-LocalUv
        $Uv = Find-Uv
    }
    else {
        @"
uv is required to manage this project's Python environment.

Install uv first, or rerun with:

  `$env:INSTALL_UV = "1"; powershell -ExecutionPolicy Bypass -File scripts\bootstrap_env.ps1

This installs uv into .tools\bin\ for this repository without modifying shell profiles.
"@ | Write-Error
        exit 1
    }
}

if (-not $Uv) {
    Write-Error "uv installation did not produce a usable executable."
    exit 1
}

if (Test-Path (Join-Path $RepoRoot "uv.lock")) {
    & $Uv sync --project $RepoRoot --locked
}
else {
    & $Uv sync --project $RepoRoot
}

@'
import pandas
import sklearn
import yaml
import agentic_tabular_ml

print("Environment ready:")
print(f"- pandas {pandas.__version__}")
print(f"- scikit-learn {sklearn.__version__}")
print(f"- PyYAML {yaml.__version__}")
print(f"- agentic_tabular_ml {agentic_tabular_ml.__version__}")
'@ | & $VenvPython -

Write-Host "uv: $Uv"
Write-Host "Use $VenvPython to run workflow scripts."
