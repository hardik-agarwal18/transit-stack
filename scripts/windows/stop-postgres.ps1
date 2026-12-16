[CmdletBinding()]
param([switch]$RemoveVolume)
$ErrorActionPreference = 'Stop'
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
Set-Location $repoRoot
$composeArgs = @('--project-directory', $repoRoot, '-f', 'deploy/compose/compose.dev.yaml', 'down')
if ($RemoveVolume) { $composeArgs += '-v' }
docker compose @composeArgs
if ($LASTEXITCODE -ne 0) { throw 'docker compose down failed.' }
if ($RemoveVolume) { Write-Warning 'The PostgreSQL data volume was removed.' }
