[CmdletBinding()]
param()
$ErrorActionPreference = 'Stop'
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$androidDir = Join-Path $repoRoot 'upstream\vehicle-positions\android'
if (-not (Test-Path (Join-Path $androidDir 'gradlew.bat'))) {
    throw 'Android project not found. Initialize the Vehicle Positions submodule first.'
}
Push-Location $androidDir
try {
    .\gradlew.bat :app:assembleDebug
    if ($LASTEXITCODE -ne 0) { throw 'Gradle build failed.' }
    $apk = Join-Path $androidDir 'app\build\outputs\apk\debug\app-debug.apk'
    if (-not (Test-Path $apk)) { throw 'Build completed but APK was not found.' }
    Write-Host "APK: $apk" -ForegroundColor Green
}
finally { Pop-Location }
