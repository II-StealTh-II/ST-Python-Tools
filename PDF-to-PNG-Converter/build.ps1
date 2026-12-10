# PdfToPng.exe 빌드 스크립트 (결과: dist\PdfToPng.exe)
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
.\.venv\Scripts\pyinstaller.exe --noconfirm --onefile --windowed --name PdfToPng `
    --exclude-module onnxruntime --exclude-module numpy --exclude-module networkx `
    --exclude-module pymupdf4llm --exclude-module pymupdf_layout `
    --exclude-module yaml --exclude-module tabulate `
    pdf_to_png.py
