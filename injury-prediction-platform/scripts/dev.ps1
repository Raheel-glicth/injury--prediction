# Starts the backend (FastAPI) and frontend (Next.js) for local development.
# Run from the injury-prediction-platform directory:
#   .\scripts\dev.ps1

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$backend = Join-Path $root "backend"
$frontend = Join-Path $root "frontend"

function Assert-PortFree {
    param([int]$Port, [string]$Name)
    $existing = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue
    if ($existing) {
        $pids = ($existing | Select-Object -ExpandProperty OwningProcess -Unique) -join ", "
        Write-Host "[$Name] Port $Port is already in use by process(es): $pids" -ForegroundColor Yellow
        Write-Host "  Run .\scripts\stop.ps1 to stop them, or start $Name on another port." -ForegroundColor Yellow
        return $false
    }
    return $true
}

if (Assert-PortFree 8000 "backend") {
    Write-Host "Starting backend on http://localhost:8000 ..." -ForegroundColor Green
    Start-Process powershell -ArgumentList @(
        "-NoExit", "-Command",
        "Set-Location '$backend'; .\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000"
    )
} else {
    Write-Host "Reusing the backend already running on port 8000." -ForegroundColor Yellow
}

if (Assert-PortFree 3000 "frontend") {
    Write-Host "Starting frontend on http://localhost:3000 ..." -ForegroundColor Green
    Start-Process powershell -ArgumentList @(
        "-NoExit", "-Command",
        "Set-Location '$frontend'; npm run dev"
    )
} else {
    Write-Host "Reusing the frontend already running on port 3000." -ForegroundColor Yellow
}

Write-Host ""
Write-Host "Open the app:        http://localhost:3000" -ForegroundColor Cyan
Write-Host "Backend API:         http://localhost:8000" -ForegroundColor Cyan
Write-Host "API docs (Swagger):  http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host ""
Write-Host "Stop everything with .\scripts\stop.ps1" -ForegroundColor Gray
