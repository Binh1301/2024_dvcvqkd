function Find-BenchmarkPython([string]$PythonExe) {
    $choices = @($PythonExe)
    if (-not $PythonExe) {
        $choices = @("$env:LOCALAPPDATA\Python\pythoncore-3.12-64\python.exe",
                     "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe",
                     'python.exe', 'py.exe')
    }
    foreach ($candidate in $choices) {
        $cmd = Get-Command $candidate -ErrorAction SilentlyContinue | Select-Object -First 1
        if (-not $cmd) { continue }
        $extra = @()
        if ($cmd.Name -eq 'py.exe') { $extra = @('-3.12') }
        $found = & $cmd.Source @extra -I -c "import sys,struct;print(sys.executable if sys.version_info[:3]==(3,12,10) and struct.calcsize('P')==8 else '')"
        if ($LASTEXITCODE -eq 0 -and $found) { return $found }
    }
    throw 'Install CPython 3.12.10 x64 (locked CPU preflight) or specify -PythonExe.'
}

function Invoke-BenchmarkPython {
    & $python -B -X utf8 @args
    if ($LASTEXITCODE -ne 0) { throw "Python exited with code $LASTEXITCODE" }
}
