[CmdletBinding()]
param([int]$Port = 8081)
$ErrorActionPreference = 'Stop'
if (-not (Get-Command adb -ErrorAction SilentlyContinue)) { throw 'adb was not found on PATH. Install Android SDK Platform Tools.' }
adb devices
if ($LASTEXITCODE -ne 0) { throw 'adb devices failed.' }
adb reverse "tcp:$Port" "tcp:$Port"
if ($LASTEXITCODE -ne 0) { throw 'adb reverse failed. Authorize USB debugging on the phone.' }
Write-Host "Phone can now use http://localhost:$Port in the debug driver app." -ForegroundColor Green
