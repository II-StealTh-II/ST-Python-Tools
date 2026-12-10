# 'PNG to ICO Converter.exe' 빌드 스크립트 (결과: dist\PNG to ICO Converter.exe)
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
.\.venv\Scripts\python.exe -m PyInstaller --noconfirm --onefile --windowed --name 'PNG to ICO Converter' `
    --icon src\png_to_ico\assets\app.ico `
    --add-data 'src\png_to_ico\assets;png_to_ico\assets' `
    --add-data 'src\png_to_ico\view\Main.qml;png_to_ico\view' `
    --paths src `
    --exclude-module tkinter `
    src\png_to_ico\__main__.py
