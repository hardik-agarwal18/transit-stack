[CmdletBinding()]
param()
$ErrorActionPreference = 'Stop'
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
Set-Location $repoRoot

if (-not (Test-Path '.local\maglev\config.docker.json')) {
    throw 'Maglev config missing. Run scripts/windows/configure-maglev.ps1 first.'
}
if (-not (Test-Path 'upstream\maglev\Dockerfile')) {
    throw 'Maglev submodule missing. Run scripts/windows/add-upstream-submodules.ps1 first.'
}
try {
    Invoke-RestMethod 'http://localhost:8081/health' -TimeoutSec 3 | Out-Null
} catch {
    throw 'Vehicle Positions must be running on localhost:8081 before starting Maglev.'
}

docker compose --project-directory $repoRoot -f compose.maglev.yaml up -d --build
if ($LASTEXITCODE -ne 0) { throw 'Maglev Compose startup failed.' }
Write-Host 'Maglev container started. Verify: Invoke-RestMethod http://localhost:4000/healthz' -ForegroundColor Green
