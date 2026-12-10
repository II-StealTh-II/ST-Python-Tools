# PdfToPng.exe 빌드 스크립트 (결과: dist\PdfToPng.exe)
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
.\.venv\Scripts\python.exe -m PyInstaller --noconfirm --onefile --windowed --name PdfToPng `
    --paths src `
    --exclude-module tkinter `
    --exclude-module onnxruntime --exclude-module numpy --exclude-module networkx `
    --exclude-module pymupdf4llm --exclude-module pymupdf_layout `
    --exclude-module yaml --exclude-module tabulate `
    src\pdf_to_png\__main__.py
