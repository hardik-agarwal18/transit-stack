[CmdletBinding()]
param()
$ErrorActionPreference = 'Stop'

$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
Set-Location $repoRoot

if (-not (Test-Path (Join-Path $repoRoot '.git'))) {
    throw 'Initialize the parent repository first: git init -b main'
}

$modules = @(
    @{ Name = 'vehicle-positions'; Url = 'https://github.com/OneBusAway/vehicle-positions.git' },
    @{ Name = 'maglev'; Url = 'https://github.com/OneBusAway/maglev.git' },
    @{ Name = 'watchdog'; Url = 'https://github.com/OneBusAway/watchdog.git' },
    @{ Name = 'maglev-validator'; Url = 'https://github.com/OneBusAway/maglev-validator.git' }
)

New-Item -ItemType Directory -Force -Path (Join-Path $repoRoot 'upstream') | Out-Null
foreach ($module in $modules) {
    $path = "upstream/$($module.Name)"
    if (Test-Path (Join-Path $repoRoot $path)) {
        Write-Host "Already exists, skipping: $path" -ForegroundColor Yellow
        continue
    }
    Write-Host "Adding $path ..." -ForegroundColor Cyan
    git submodule add $module.Url $path
    if ($LASTEXITCODE -ne 0) { throw "git submodule add failed for $path" }
}
Write-Host 'Submodules added. Review .gitmodules, then commit the gitlinks.' -ForegroundColor Green
