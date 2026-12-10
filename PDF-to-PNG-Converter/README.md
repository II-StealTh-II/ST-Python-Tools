# PDF to PNG Converter

PDF 파일을 **페이지마다 PNG 이미지 한 장씩**으로 변환하는 Windows 프로그램입니다.
팩스 앱으로 보낼 이미지처럼, PDF를 페이지별 이미지로 빠르게 만들 때 씁니다.

## 다운로드
[Releases](https://github.com/II-StealTh-II/ST-Python-Tools/releases) 페이지에서 `PDF to PNG Converter v1.0.0`처럼 제목이 `PDF to PNG Converter`로 시작하는 릴리스, 또는 여러 도구를 함께 담은 `ST-Python-Tools v1.0.0` 릴리스의 `PDF to PNG Converter.exe`를 받으세요.
설치 없이 바로 실행되며, Python이 없어도 됩니다.

## 사용법
`PDF to PNG Converter.exe`를 실행하면 변환 창이 열립니다.

1. PDF 파일을 창에 **끌어다 놓거나** `파일 추가…`로 고릅니다. 여러 개를 담아도 됩니다.
2. **해상도**(기본 200 DPI)와 **저장 위치**를 고릅니다.
3. `변환 시작`을 누르면 진행 막대와 결과 로그가 표시됩니다. 도중에 `취소`할 수 있습니다.
4. `변환이 끝나면 결과 폴더 열기`가 켜져 있으면 끝난 뒤 탐색기로 결과 폴더를 엽니다. 탐색기 창이 너무 많이 뜨지 않도록 최대 5개까지만 엽니다.

PDF가 아닌 파일이나 이미 목록에 있는 파일은 담지 않고 건너뜁니다. 건너뛴 PDF가 아닌 파일은 결과 로그에 표시됩니다.

PDF를 `PDF to PNG Converter.exe`(또는 바로가기)에 끌어다 놓으면 그 파일들이 목록에 담긴 채로 창이 열립니다.

### 결과물 위치
PDF가 있는 폴더(또는 지정한 저장 위치)에 `<파일명>_png` 폴더가 만들어집니다.

```
문서.pdf
문서_png/
├─ 문서_1.png
├─ 문서_2.png
└─ 문서_3.png
```

- 페이지가 10쪽 이상이면 `문서_01.png`처럼 자릿수를 맞춰 이름을 붙여, 탐색기에서 순서대로 정렬됩니다.
- 같은 이름의 파일이 이미 있으면 덮어씁니다.

### 출력 형식
- 해상도: 기본 **200 DPI** (A4 기준 1654×2339 픽셀), 100~400 DPI 중 선택 가능
- 색상: 원본 그대로(컬러)

200 DPI는 팩스의 고화질(Fine) 모드(204×196 DPI)와 비슷한 수준입니다.
흑백 변환은 팩스 앱에서 처리하므로 따로 하지 않습니다.

## 바로가기 만들기
`PDF to PNG Converter.exe`를 원하는 폴더에 두고, 오른쪽 클릭 → **추가 옵션 표시 → 바로 가기 만들기**로 만든 바로가기를 바탕화면 등에 두면 됩니다.
바로가기에 PDF를 끌어다 놓아도 똑같이 동작합니다.

## 직접 빌드하기
필요한 것: Windows, Python 3.14

의존성은 프로젝트 폴더의 가상환경(`.venv`)에만 설치합니다.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\build.ps1
```

결과물은 `dist\PDF to PNG Converter.exe`에 만들어집니다.
개발 중에는 빌드 없이 `$env:PYTHONPATH='src'; .\.venv\Scripts\python.exe -m pdf_to_png`로 바로 실행할 수 있습니다.

### 앱 아이콘 다시 만들기
아이콘은 `tools/make_icon.py`가 코드로 그립니다. 디자인을 고친 뒤 아래 명령으로 `src/pdf_to_png/assets/app.ico`를 다시 만들고 빌드하세요.

```powershell
.\.venv\Scripts\python.exe tools\make_icon.py
```

## 버전 관리
이 프로젝트는 여러 도구를 함께 담는 [ST-Python-Tools](https://github.com/II-StealTh-II/ST-Python-Tools) 저장소의 `PDF-to-PNG-Converter` 폴더에 있습니다.

- 변경 사항은 이 폴더의 `CHANGELOG.md`에서 `[Unreleased]` 섹션에 쌓아 두었다가, 릴리스할 때 버전 번호로 바꿉니다.
- 릴리스 전에 `APP_VERSION`과 CHANGELOG의 버전을 똑같이 맞춥니다. 다르면 릴리스 빌드가 멈춥니다.

### 릴리스 (GitHub Actions 자동 빌드)
| 경우 | 방법 | 태그 | 릴리스 제목 |
|---|---|---|---|
| 이 도구만 | `pdf-to-png-converter/v1.0.0` 태그 푸시 | `pdf-to-png-converter/v1.0.0` | `PDF to PNG Converter v1.0.0` |
| 여러 도구를 한 번에 (버전이 같을 때) | Actions 탭 → `Release` → `Run workflow`에서 도구 체크, 버전 입력 | `v1.0.0` | `ST-Python-Tools v1.0.0` |

수동 실행에서 도구를 하나만 체크하면 태그 푸시와 같은 단독 릴리스가 됩니다.
빌드 대상 목록은 저장소의 `.github/release-tools.json`, 워크플로는 `.github/workflows/release.yml`에 있습니다.

## 폴더 구조
| 경로 | 설명 | Git 포함 |
|---|---|---|
| `src/pdf_to_png/model/` | PDF→PNG 변환 로직 (Qt와 무관) | O |
| `src/pdf_to_png/viewmodel/` | 화면 상태 관리, 백그라운드 변환 작업 | O |
| `src/pdf_to_png/view/Main.qml` | 화면 (QML, Windows 11 스타일) | O |
| `src/pdf_to_png/__main__.py` | 진입점 | O |
| `src/pdf_to_png/assets/app.ico` | 앱 아이콘 | O |
| `tools/make_icon.py` | 앱 아이콘 생성 스크립트 | O |
| `build.ps1`, `build.spec` | exe 빌드 스크립트와 PyInstaller 설정 (쓰지 않는 Qt 구성 요소 제외) | O |
| `requirements.txt` | 의존성 목록 (PyMuPDF, PySide6, PyInstaller) | O |
| `README.md`, `CHANGELOG.md` | 문서 | O |
| `.venv/` | 가상환경 | X |
| `build/`, `dist/` | 빌드 중간 파일·결과물 | X |
| `*.lnk` | 개인 바로가기 | X |

## 사용한 라이브러리
- [PyMuPDF](https://github.com/pymupdf/PyMuPDF): PDF 렌더링 (AGPL-3.0)
- [PySide6](https://doc.qt.io/qtforpython-6/): Qt6 GUI (LGPL-3.0)
- [PyInstaller](https://github.com/pyinstaller/pyinstaller): exe 패키징
