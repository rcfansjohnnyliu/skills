# CAD runtime

Use the [repository](../../../../README.md) with Python 3.11 or newer. In a source
checkout, run from its root or use an absolute path to its `src` in PYTHONPATH.
For a separate workspace set `CAD_AGENT_ROOT` to this checkout. In PowerShell, run
the following from the repository root once per shell.

```powershell
$env:CAD_AGENT_ROOT = (Get-Location).Path
$env:PYTHONPATH = Join-Path $env:CAD_AGENT_ROOT src
python -B -m cad_engineering_agent --help
# Install requirements-m2.txt in this interpreter to use M2.
python -B -m cad_engineering_agent.v03.m2 --help
```

When installed as a wheel, locate the reference files under
`share/cad-engineering-agent` in the Python environment. Use the installed
`cad-agent` CLI or `python -B -m cad_engineering_agent` in the working project.
If the skills were copied alone, resolve repository links from the original
checkout using CAD_AGENT_ROOT. Keep inputs and outputs in the task workspace.
Pass the absolute path of the issued job to the desktop worker.

Use [M2 commands and examples](../../../../README_M2.md) for hybrid operations.
The launcher is `scripts/fusion-run-native.ps1`. Its M2 worker is
`src/cad_engineering_agent/v03/hosts/fusion_m2.py`. Use the standard Fusion
adapter for legacy jobs. Desktop operations need the installed CAD application
and a permitted desktop session.
