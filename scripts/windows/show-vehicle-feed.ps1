[CmdletBinding()]
param([string]$BaseUrl = 'http://localhost:8081')
$ErrorActionPreference = 'Stop'
$url = "$($BaseUrl.TrimEnd('/'))/gtfs-rt/vehicle-positions?format=json"
$response = Invoke-RestMethod -Method Get -Uri $url
$response | ConvertTo-Json -Depth 30
