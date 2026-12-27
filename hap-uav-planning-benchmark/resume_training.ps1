param(
    [ValidateSet('extended','cpu-panel','all')][string]$Study = 'extended',
    [ValidateSet('cpu','cuda','auto')][string]$Device = 'cpu',
    [switch]$DryRun,
    [switch]$ConfirmHandoff
)
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\pc_python.ps1"
$python = Find-BenchmarkPython "$PSScriptRoot\.venv\Scripts\python.exe"
$options = @('--study', $Study, '--device', $Device)
if ($DryRun) { $options += '--dry-run' }
if ($ConfirmHandoff) { $options += '--confirm-handoff' }
Invoke-BenchmarkPython "$PSScriptRoot\pc_resume.py" @options
