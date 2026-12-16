[CmdletBinding()]
param([switch]$RemoveVolume)
$ErrorActionPreference = 'Stop'
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
Set-Location $repoRoot
$composeArgs = @('--project-directory', $repoRoot, '-f', 'compose.maglev.yaml', 'down')
if ($RemoveVolume) { $composeArgs += '-v' }
docker compose @composeArgs
if ($LASTEXITCODE -ne 0) { throw 'Maglev Compose shutdown failed.' }
if ($RemoveVolume) { Write-Warning 'Maglev SQLite volume removed; this deletes its imported transit database.' }
