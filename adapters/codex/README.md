# Codex Adapter

Install the `tabular-ml-lab` skill into a Codex-compatible workspace.

macOS/Linux:

```bash
bash adapters/codex/install.sh /path/to/workspace
```

Windows PowerShell:

```powershell
powershell -ExecutionPolicy Bypass -File adapters\codex\install.ps1 -WorkspaceRoot C:\path\to\workspace
```

The installer copies `skills/tabular-ml-lab/` into `.agents/skills/tabular-ml-lab`. It does not install Python dependencies.
