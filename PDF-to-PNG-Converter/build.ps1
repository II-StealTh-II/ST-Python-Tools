# 'PDF to PNG Converter.exe' 빌드 스크립트 (결과: dist\PDF to PNG Converter.exe)
# 세부 설정은 build.spec에 있다.
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
.\.venv\Scripts\python.exe -m PyInstaller --noconfirm build.spec
