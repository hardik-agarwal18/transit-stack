[CmdletBinding()]
param()
$ErrorActionPreference = 'Stop'
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
Set-Location $repoRoot

if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    throw 'Docker CLI was not found. Install/start Docker Desktop first.'
}
if (-not (Test-Path (Join-Path $repoRoot '.env'))) {
    throw 'Missing .env. Run: Copy-Item .env.example .env, then set VP_DB_PASSWORD.'
}

docker compose --project-directory $repoRoot -f deploy/compose/compose.dev.yaml up -d vp-postgres
if ($LASTEXITCODE -ne 0) { throw 'PostgreSQL container failed to start.' }
Write-Host 'PostgreSQL started. Check with: docker compose --project-directory . -f deploy/compose/compose.dev.yaml ps' -ForegroundColor Green
