# Stops the local dev servers started by .\scripts\dev.ps1.
# Only kills processes listening on ports 3000 (frontend) and 8000 (backend).

$ports = 3000, 8000
foreach ($port in $ports) {
    $listeners = Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue
    if (-not $listeners) { continue }
    $pids = $listeners | Select-Object -ExpandProperty OwningProcess -Unique
    foreach ($pid in $pids) {
        $proc = Get-Process -Id $pid -ErrorAction SilentlyContinue
        if ($proc) {
            Write-Host "Stopping PID $pid ($($proc.ProcessName)) on port $port" -ForegroundColor Yellow
            Stop-Process -Id $pid -Force
        }
    }
}
Write-Host "Dev servers stopped (ports 3000 and 8000)." -ForegroundColor Green
