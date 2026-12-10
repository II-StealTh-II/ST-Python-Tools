# 변경 기록

## [Unreleased]
### 변경
- 프로그램 이름을 `PDF to PNG Converter`로 바꿈 (실행 파일: `PDF to PNG Converter.exe`)
- tkinter 대신 Qt6(PySide6) 기반 GUI 창으로 바꿈
- 빌드 스크립트가 `python -m PyInstaller`로 빌드하도록 바꿈
- 코드를 MVVM 구조(`src/pdf_to_png/model`, `viewmodel`, `view`)로 나눔
### 추가
- 창에 PDF를 끌어다 놓거나 `파일 추가`로 여러 파일을 목록에 담아 한꺼번에 변환
- 해상도(100/150/200/300/400 DPI) 선택
- 저장 위치를 원하는 폴더로 지정 (기본값은 PDF와 같은 폴더)
- 진행 막대, 결과 로그, 변환 취소
- 변환이 끝나면 결과 폴더 열기 (선택)
- 앱 아이콘 (exe와 창에 적용, `tools/make_icon.py`로 생성)
### 제거
- 이전 tkinter 스크립트 `pdf_to_png.py`

## [1.0.0] - 2026-12-10
### 추가
- PDF를 끌어다 놓으면 페이지마다 PNG로 변환하는 프로그램(`PdfToPng.exe`)
- 더블클릭하면 파일 선택 창이 열리고, 변환 결과를 알림 창으로 표시
- 빌드 스크립트(`build.ps1`)
