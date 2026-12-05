param([string]$Wheelhouse = "", [string]$Python = "python")
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
function Invoke-Checked {
    param([string]$Exe,[string[]]$Arguments)
    & $Exe @Arguments
    if ($LASTEXITCODE -ne 0) { throw "Command failed: $Exe (exit $LASTEXITCODE)" }
}
Invoke-Checked $Python @("-c","import sys; assert sys.version_info[:2] in ((3,11),(3,12)), 'Python 3.11 or 3.12 required'")
if ($Wheelhouse -eq "") {
    $Version = & $Python -c "import sys; print(str(sys.version_info.major)+'.'+str(sys.version_info.minor))"
    if ($LASTEXITCODE -ne 0) { throw "Cannot identify Python" }
    $Wheelhouse = Join-Path $PSScriptRoot ".wheelhouse-$Version"
    if (!(Test-Path $Wheelhouse)) {
        Invoke-Checked $Python @("scripts/wheelhouse.py","prepare",$Wheelhouse)
    }
}
$Wheelhouse = (Resolve-Path $Wheelhouse).Path
Invoke-Checked $Python @("scripts/wheelhouse.py","verify",$Wheelhouse)
Invoke-Checked $Python @("-m","venv",".venv")
$Venv = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
Invoke-Checked $Venv @("-m","pip","--disable-pip-version-check","install","--no-index","--find-links",$Wheelhouse,"-r","requirements-lock.txt","aethergraph")
Invoke-Checked $Venv @("-m","pip","check")
Invoke-Checked $Venv @("-m","aethergraph","doctor")
