param(
    [Parameter(Mandatory)][string]$Snapshot,
    [string]$Sha256,
    [string]$PythonExe,
    [string]$Benchmark = (Get-Location).Path
)
$ErrorActionPreference = 'Stop'
if (Test-Path -LiteralPath "$PSScriptRoot\pc_restore.py") { $Benchmark = $PSScriptRoot }
. "$Benchmark\pc_python.ps1"
$python = Find-BenchmarkPython $PythonExe
$options = @()
if ($Sha256) { $options = @('--sha256', $Sha256) }
Invoke-BenchmarkPython "$Benchmark\pc_restore.py" (Resolve-Path -LiteralPath $Snapshot).Path @options
