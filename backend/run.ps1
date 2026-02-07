# Run script: create venv, install deps, and start uvicorn
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $root

if (-Not (Test-Path .venv)) {
    python -m venv .venv
}

Write-Output "Activating virtual environment and installing requirements..."
& .\.venv\Scripts\python.exe -m pip install --upgrade pip
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt

Write-Output "Starting uvicorn server (background)..."
Start-Process -NoNewWindow -FilePath .\.venv\Scripts\python.exe -ArgumentList "-m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload"
Write-Output "Server started. Visit http://127.0.0.1:8000/docs"
