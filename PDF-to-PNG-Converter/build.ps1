# 'PDF to PNG Converter.exe' 빌드 스크립트 (결과: dist\PDF to PNG Converter.exe)
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
.\.venv\Scripts\python.exe -m PyInstaller --noconfirm --onefile --windowed --name 'PDF to PNG Converter' `
    --icon src\pdf_to_png\assets\app.ico `
    --add-data 'src\pdf_to_png\assets;pdf_to_png\assets' `
    --add-data 'src\pdf_to_png\view\Main.qml;pdf_to_png\view' `
    --paths src `
    --exclude-module tkinter `
    --exclude-module onnxruntime --exclude-module numpy --exclude-module networkx `
    --exclude-module pymupdf4llm --exclude-module pymupdf_layout `
    --exclude-module yaml --exclude-module tabulate `
    src\pdf_to_png\__main__.py
