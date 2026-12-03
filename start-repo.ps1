param(
  [int]$Port = 8765,
  [switch]$Lan
)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$server = Join-Path $root 'server.py'
$bind = if ($Lan) { '0.0.0.0' } else { '127.0.0.1' }

$listener = Get-NetTCPConnection -State Listen -LocalPort $Port -ErrorAction SilentlyContinue
if ($listener) {
  Write-Output "Repository already listening on port $Port (PID $($listener.OwningProcess))."
  exit 0
}

$pythonCandidates = @(
  'C:\Users\lin\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\pythonw.exe',
  'C:\Users\lin\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe',
  'D:\deepseek\resources\runtime\primary-runtime\dependencies\python\pythonw.exe',
  'D:\deepseek\resources\runtime\primary-runtime\dependencies\python\python.exe',
  (Get-Command python -ErrorAction SilentlyContinue | Where-Object { $_.Source -notmatch 'WindowsApps' } | Select-Object -ExpandProperty Source)
) | Where-Object { $_ -and (Test-Path $_) }

$python = $pythonCandidates | Select-Object -First 1
if (-not $python) {
  throw 'Python not found. Install Python or edit start-repo.ps1.'
}

$process = Start-Process -FilePath $python `
  -ArgumentList @($server, '--host', $bind, '--port', "$Port") `
  -WorkingDirectory $root `
  -WindowStyle Hidden `
  -PassThru

Start-Sleep -Milliseconds 1200
$check = Get-NetTCPConnection -State Listen -LocalPort $Port -ErrorAction SilentlyContinue
if ($check) {
  if ($bind -eq '0.0.0.0') {
    Write-Output "Repository started on all interfaces, port $Port (PID $($process.Id))."
  } else {
    Write-Output "Repository started: http://127.0.0.1:$Port/ (PID $($process.Id))"
  }
} else {
  Write-Error "Repository failed to start."
  exit 1
}
