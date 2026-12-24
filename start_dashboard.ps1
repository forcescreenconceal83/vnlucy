$ErrorActionPreference = "Stop"

$ProjectDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$PythonExe = Resolve-Path (Join-Path $ProjectDir "..\.venv\Scripts\python.exe")

Write-Host "Starting CryptoPulse FastAPI Backend on http://127.0.0.1:8000 ..." -ForegroundColor Cyan
$backend = Start-Process -FilePath $PythonExe `
    -ArgumentList "-m", "uvicorn", "main:app", "--host", "127.0.0.1", "--port", "8000" `
    -WorkingDirectory $ProjectDir `
    -PassThru

Start-Sleep -Seconds 2

Write-Host "Starting CryptoPulse Streamlit Terminal on http://localhost:8501 ..." -ForegroundColor Green
try {
    & $PythonExe -m streamlit run (Join-Path $ProjectDir "app.py") --server.port 8501
}
finally {
    if ($backend -and !$backend.HasExited) {
        Write-Host "Stopping FastAPI Backend..." -ForegroundColor Yellow
        Stop-Process -Id $backend.Id -Force
    }
}
