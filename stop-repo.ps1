param([int]$Port = 8765)
$listener = Get-NetTCPConnection -State Listen -LocalPort $Port -ErrorAction SilentlyContinue
if (-not $listener) {
  Write-Output "No listener on port $Port."
  exit 0
}
foreach ($pidValue in ($listener.OwningProcess | Select-Object -Unique)) {
  Stop-Process -Id $pidValue -Force -ErrorAction SilentlyContinue
  Write-Output "Stopped PID $pidValue."
}
