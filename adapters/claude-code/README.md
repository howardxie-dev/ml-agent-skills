# Claude Code Adapter

Install the `tabular-ml-lab` skill into a Claude Code-compatible workspace.

macOS/Linux:

```bash
bash adapters/claude-code/install.sh /path/to/workspace
```

Windows PowerShell:

```powershell
powershell -ExecutionPolicy Bypass -File adapters\claude-code\install.ps1 -WorkspaceRoot C:\path\to\workspace
```

The installer copies `skills/tabular-ml-lab/` into `.claude/skills/tabular-ml-lab`. It does not install Python dependencies.
