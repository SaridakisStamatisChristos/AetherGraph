$ErrorActionPreference = "Stop"
$Python = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
if (!(Test-Path $Python)) { Write-Error "Run install.ps1 first"; exit 2 }
& $Python -m aethergraph @args
exit $LASTEXITCODE
