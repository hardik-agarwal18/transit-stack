[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)] [string]$AdminEmail,
    [Parameter(Mandatory = $true)] [string]$AdminPassword,
    [string]$BaseUrl = 'http://localhost:8081',
    [string]$DriverName = 'Demo Driver',
    [string]$DriverEmail = 'driver@transit-stack.local',
    [string]$DriverPassword = 'demo-driver-password-123',
    [string]$VehicleId = 'bus-001',
    [string]$VehicleLabel = 'Dhanbad Demo Bus 001'
)
$ErrorActionPreference = 'Stop'
$base = $BaseUrl.TrimEnd('/')

$loginBody = @{ email = $AdminEmail; password = $AdminPassword } | ConvertTo-Json
$login = Invoke-RestMethod -Method Post -Uri "$base/api/v1/auth/login" -ContentType 'application/json' -Body $loginBody
if (-not $login.token) { throw 'Admin login did not return a token.' }
$headers = @{ Authorization = "Bearer $($login.token)" }

$driverBody = @{
    name = $DriverName
    email = $DriverEmail
    password = $DriverPassword
    role = 'driver'
} | ConvertTo-Json
$driver = Invoke-RestMethod -Method Post -Uri "$base/api/v1/admin/users" -Headers $headers -ContentType 'application/json' -Body $driverBody
if (-not $driver.id) { throw 'Driver creation response did not include an id.' }

$vehicleBody = @{
    id = $VehicleId
    label = $VehicleLabel
    agency_tag = 'DHANBAD_DEMO'
} | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri "$base/api/v1/admin/vehicles" -Headers $headers -ContentType 'application/json' -Body $vehicleBody | Out-Null

$assignmentBody = @{ user_id = [int]$driver.id; vehicle_id = $VehicleId } | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri "$base/api/v1/admin/assignments" -Headers $headers -ContentType 'application/json' -Body $assignmentBody | Out-Null

Write-Host 'Demo driver, vehicle and assignment created.' -ForegroundColor Green
Write-Host "Driver ID: $($driver.id)"
Write-Host "Driver login: $DriverEmail"
Write-Host "Vehicle: $VehicleId"
Write-Host 'Store the driver password securely; it is not printed.' -ForegroundColor Yellow
