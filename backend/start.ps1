$ErrorActionPreference = "Stop"

$backendRoot = $PSScriptRoot
$python = Join-Path $backendRoot "venv\Scripts\python.exe"

if (-not (Test-Path $python)) {
    throw "Backend virtual environment not found at $python. Create backend\venv and install requirements first."
}

Set-Location $backendRoot
& $python -m uvicorn app.main:app --host 127.0.0.1 --port 8002 --reload --reload-dir (Join-Path $backendRoot "app")
