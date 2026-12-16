[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [ValidateLength(8, 128)]
    [string]$AdminPassword,
    [string]$AdminEmail = 'admin@transit-stack.local',
    [int]$Port = 8081
)
$ErrorActionPreference = 'Stop'
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$vpDir = Join-Path $repoRoot 'upstream\vehicle-positions'
$gtfsZip = Join-Path $repoRoot 'data\demo-school\dhanbad-school-demo-gtfs.zip'

if (-not (Test-Path (Join-Path $vpDir 'go.mod'))) {
    throw 'Vehicle Positions submodule is missing. Run scripts/windows/add-upstream-submodules.ps1 first.'
}
if (-not (Test-Path $gtfsZip)) {
    throw "GTFS ZIP not found: $gtfsZip"
}
if (-not (Test-Path (Join-Path $repoRoot '.env'))) {
    throw 'Missing .env. Copy .env.example to .env and configure VP_DB_PASSWORD first.'
}
if (-not (Test-NetConnection -ComputerName 127.0.0.1 -Port 5433 -InformationLevel Quiet)) {
    throw 'PostgreSQL is not reachable at 127.0.0.1:5433. Run scripts/windows/start-postgres.ps1.'
}

# Generate a fresh 256-bit JWT signing secret for this local server process.
$bytes = New-Object byte[] 32
$rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
try { $rng.GetBytes($bytes) } finally { $rng.Dispose() }
$jwtSecret = (($bytes | ForEach-Object { $_.ToString('x2') }) -join '')

$env:PORT = "$Port"
# Read local database settings from .env so Compose and the Go process use the same values.
$envLines = Get-Content (Join-Path $repoRoot '.env')
$settings = @{}
foreach ($line in $envLines) {
    if ($line -match '^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)\s*$' -and $line -notmatch '^\s*#') {
        $settings[$matches[1]] = $matches[2].Trim()
    }
}
$dbUser = if ($settings.ContainsKey('VP_DB_USER')) { $settings['VP_DB_USER'] } else { 'postgres' }
$dbPassword = if ($settings.ContainsKey('VP_DB_PASSWORD')) { $settings['VP_DB_PASSWORD'] } else { throw 'VP_DB_PASSWORD is missing from .env' }
$dbName = if ($settings.ContainsKey('VP_DB_NAME')) { $settings['VP_DB_NAME'] } else { 'vehicle_positions' }
$dbPort = if ($settings.ContainsKey('VP_DB_HOST_PORT')) { $settings['VP_DB_HOST_PORT'] } else { '5433' }
$encodedUser = [System.Uri]::EscapeDataString($dbUser)
$encodedPassword = [System.Uri]::EscapeDataString($dbPassword)
$encodedDbName = [System.Uri]::EscapeDataString($dbName)
$env:DATABASE_URL = "postgres://${encodedUser}:${encodedPassword}@127.0.0.1:${dbPort}/${encodedDbName}?sslmode=disable"
$env:JWT_SECRET = $jwtSecret
$env:GTFS_STATIC_URL = (Resolve-Path $gtfsZip).Path
$env:STALENESS_THRESHOLD = '5m'
$env:ADMIN_BOOTSTRAP_EMAIL = $AdminEmail
$env:ADMIN_BOOTSTRAP_PASSWORD = $AdminPassword

Write-Host "Starting Vehicle Positions on http://localhost:$Port" -ForegroundColor Cyan
Write-Host "GTFS: $env:GTFS_STATIC_URL"
Write-Host "Bootstrap admin: $AdminEmail"
Write-Host 'Keep this terminal open. Press Ctrl+C to stop the server.' -ForegroundColor Yellow

Push-Location $vpDir
try {
    go run .
    if ($LASTEXITCODE -ne 0) { throw "Vehicle Positions exited with code $LASTEXITCODE" }
}
finally {
    Pop-Location
    Remove-Item Env:JWT_SECRET -ErrorAction SilentlyContinue
}
