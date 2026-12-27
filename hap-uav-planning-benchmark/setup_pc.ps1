param(
    [ValidateSet('auto','cpu','cuda')][string]$Device = 'cpu',
    [ValidateSet('cu130','cu132')][string]$CudaIndex = 'cu130',
    [string]$PythonExe
)
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\pc_python.ps1"
Push-Location $PSScriptRoot
try {
    if ($PSScriptRoot.Length -gt 64 -and (Get-ItemPropertyValue 'HKLM:\SYSTEM\CurrentControlSet\Control\FileSystem' -Name LongPathsEnabled) -ne 1) {
        throw 'The PyTorch wheel exceeds MAX_PATH here. Use a short clone folder, e.g. C:\UAVpc.'
    }
    $python = Find-BenchmarkPython $PythonExe
    if (-not (Test-Path SHA256SUMS.txt)) { throw 'Restore the trusted snapshot before setup.' }
    Invoke-BenchmarkPython -c "from pc_common import ROOT; from pc_restore import verify_files, hashes, read; verify_files(ROOT, hashes(read('SHA256SUMS.txt')))"
    if (-not (Test-Path .venv\Scripts\python.exe)) { Invoke-BenchmarkPython -m venv .venv }
    $python = Find-BenchmarkPython "$PSScriptRoot\.venv\Scripts\python.exe"
    $wheel = '.\vendor\hap_uav_cvqkd-0.1.0rc1-py3-none-any.whl'
    $pipOptions = @('--no-compile','--disable-pip-version-check','--only-binary=:all:')
    if (Test-Path vendor\packages) { $pipOptions += @('--no-index','--find-links','vendor\packages') }
    Invoke-BenchmarkPython -m pip install @pipOptions -r requirements-lock.txt
    if ($Device -eq 'cuda' -or ($Device -eq 'auto' -and (Get-Command nvidia-smi.exe -ErrorAction SilentlyContinue))) {
        try {
            Invoke-BenchmarkPython -m pip install --disable-pip-version-check --only-binary=:all: --no-deps --index-url "https://download.pytorch.org/whl/$CudaIndex" "torch==2.13.0+$CudaIndex"
            Invoke-BenchmarkPython -c "import torch; print(torch.zeros(1,device='cuda').cpu())"
        } catch {
            if ($Device -eq 'cuda') { throw }
            Write-Warning 'CUDA probe failed, reinstalling the pinned CPU build.'
            Invoke-BenchmarkPython -m pip install @pipOptions --force-reinstall --no-deps 'torch===2.13.0'
        }
    } elseif ($Device -eq 'cpu') {
        Invoke-BenchmarkPython -m pip install @pipOptions --no-deps 'torch===2.13.0'
    }
    Invoke-BenchmarkPython -m pip install --disable-pip-version-check --no-deps --no-index $wheel
    Invoke-BenchmarkPython -m pip install --disable-pip-version-check --no-deps --no-index --no-build-isolation -e .
    Invoke-BenchmarkPython -m pip check
    Invoke-BenchmarkPython check_environment.py --device $Device --integrity --smoke
} finally { Pop-Location }
