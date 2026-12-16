[CmdletBinding()]
param(
    [string]$VehiclePositionsBaseUrl = 'http://host.docker.internal:8081',
    [string]$MaglevApiKey = 'transit-stack-local-dev-key'
)
$ErrorActionPreference = 'Stop'
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$maglevDir = Join-Path $repoRoot 'upstream\maglev'
$gtfsZip = Join-Path $repoRoot 'data\demo-school\dhanbad-school-demo-gtfs.zip'
$outDir = Join-Path $repoRoot '.local\maglev'
$outFile = Join-Path $outDir 'config.docker.json'

if (-not (Test-Path (Join-Path $maglevDir 'Dockerfile'))) {
    throw 'Maglev submodule is missing. Run scripts/windows/add-upstream-submodules.ps1 first.'
}
if (-not (Test-Path $gtfsZip)) { throw "GTFS ZIP not found: $gtfsZip" }
New-Item -ItemType Directory -Force -Path $outDir | Out-Null

$config = [ordered]@{
    port = 4000
    env = 'development'
    'api-keys' = @($MaglevApiKey)
    'protected-api-keys' = @('transit-stack-local-protected-key')
    'rate-limit' = 100
    'log-level' = 'debug'
    'log-format' = 'text'
    'gtfs-static-feed' = [ordered]@{
        url = '/feeds/dhanbad-school-demo-gtfs.zip'
    }
    'gtfs-rt-feeds' = @(
        [ordered]@{
            id = 'dhanbad-demo'
            'vehicle-positions-url' = "$($VehiclePositionsBaseUrl.TrimEnd('/'))/gtfs-rt/vehicle-positions"
            'trip-updates-url' = "$($VehiclePositionsBaseUrl.TrimEnd('/'))/gtfs-rt/trip-updates"
            'refresh-interval' = 10
            enabled = $true
        }
    )
    'data-path' = '/app/data/gtfs.db'
}

$json = $config | ConvertTo-Json -Depth 20
$utf8NoBom = [System.Text.UTF8Encoding]::new($false)
[System.IO.File]::WriteAllText($outFile, $json, $utf8NoBom)
Write-Host "Created local Maglev Docker config: $outFile" -ForegroundColor Green
Write-Host "Vehicle Positions feed source: $VehiclePositionsBaseUrl"
Write-Warning 'The API keys are local-development values. Do not expose this service publicly or reuse these keys in production.'
