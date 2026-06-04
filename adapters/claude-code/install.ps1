param(
    [string]$WorkspaceRoot = (Get-Location).Path
)

$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest

$ScriptDir = Split-Path -Parent $PSCommandPath
$RepoRoot = (Resolve-Path (Join-Path $ScriptDir "..\..")).Path
$TargetDir = Join-Path $WorkspaceRoot ".claude\skills\tabular-ml-lab"
$TargetParent = Split-Path -Parent $TargetDir

New-Item -ItemType Directory -Force -Path $TargetParent | Out-Null
if (Test-Path $TargetDir) {
    Remove-Item -Recurse -Force $TargetDir
}

Copy-Item -Recurse -Path (Join-Path $RepoRoot "skills\tabular-ml-lab") -Destination $TargetDir
Write-Host "Installed tabular-ml-lab skill to $TargetDir"
