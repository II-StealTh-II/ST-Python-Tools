# ADB Stay Awake.exe를 빌드합니다. 결과물: dist\ADB Stay Awake.exe
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
Set-Location $root

& .\.venv\Scripts\python.exe -m pip install -q -r requirements-dev.txt
& .\.venv\Scripts\python.exe -m PyInstaller `
    --noconfirm --clean --onefile --windowed `
    --name 'ADB Stay Awake' `
    --icon "$root\adb_stay_awake\resources\app.ico" `
    --add-data "$root\adb_stay_awake\resources\app.ico;adb_stay_awake\resources" `
    --distpath "$root\dist" `
    --paths $root `
    --workpath "$env:LOCALAPPDATA\ADB-Stay-Awake\build" `
    --specpath "$env:LOCALAPPDATA\ADB-Stay-Awake\build" `
    'scripts\run.py'
if ($LASTEXITCODE -ne 0) { throw "빌드 실패 (종료 코드 $LASTEXITCODE)" }
Write-Host "빌드 완료: $root\dist\ADB Stay Awake.exe"
