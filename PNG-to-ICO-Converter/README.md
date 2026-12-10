# PNG to ICO Converter

PNG 이미지를 **여러 해상도가 담긴 ICO 아이콘**으로 변환하는 Windows 프로그램입니다.
exe·바로가기·작업 표시줄 어디서나 선명하게 보이도록, 크기마다 LANCZOS 필터로 따로 축소해 담습니다.

## 다운로드
[Releases](https://github.com/II-StealTh-II/ST-Python-Tools/releases) 페이지에서 `PNG to ICO Converter v1.0.0`처럼 제목이 `PNG to ICO Converter`로 시작하는 릴리스, 또는 여러 도구를 함께 담은 `ST-Python-Tools v1.0.0` 릴리스의 `PNG to ICO Converter.exe`를 받으세요.
설치 없이 바로 실행되며, Python이 없어도 됩니다.

## 사용법
1. PNG 파일을 창에 **끌어다 놓거나** `파일 추가…`로 고릅니다. 여러 개를 담아도 됩니다.
2. ICO에 담을 **크기**(16~512 픽셀)와 **저장 위치**를 고릅니다. 기본값은 16~256 픽셀, PNG와 같은 폴더입니다.
3. `변환 시작`을 누르면 진행 막대와 결과 로그가 표시됩니다. 도중에 `취소`할 수 있습니다.
4. `변환이 끝나면 결과 폴더 열기`가 켜져 있으면 끝난 뒤 탐색기로 결과 폴더를 엽니다 (최대 5개).

PNG가 아닌 파일은 건너뛰고 결과 로그에 표시합니다.
PNG를 exe(또는 바로가기)에 끌어다 놓으면 그 파일들이 목록에 담긴 채로 창이 열립니다.

### 출력 형식
- 파일 이름: `<파일명>.ico` (같은 이름이 있으면 덮어씀)
- 포함 크기: 16, 20, 24, 32, 40, 48, 64, 96, 128, 256, 512 픽셀 중 원하는 것만 고를 수 있음 (기본값은 16~256)
  - `기본(16~256)`, `모두(16~512)`, `모두 해제` 버튼으로 한꺼번에 고를 수 있습니다.
  - 512는 고해상도 화면용입니다. ICO 표준 크기 칸은 256까지라, 512는 PNG 압축 항목으로 담깁니다 (Windows Vista 이상).
- 정사각형이 아닌 이미지는 늘리지 않고 투명 여백을 넣어 가운데에 맞춥니다.
- 원본은 256×256 이상이면 가장 선명합니다.

## 직접 빌드하기
필요한 것: Windows, Python 3.14

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\build.ps1
```

결과물은 `dist\PNG to ICO Converter.exe`에 만들어집니다.
개발 중에는 `$env:PYTHONPATH='src'; .\.venv\Scripts\python.exe -m png_to_ico`로 바로 실행할 수 있습니다.

앱 아이콘은 `tools/make_icon.py`가 코드로 그립니다: `.\.venv\Scripts\python.exe tools\make_icon.py`

## 버전 관리
이 프로젝트는 여러 도구를 함께 담는 [ST-Python-Tools](https://github.com/II-StealTh-II/ST-Python-Tools) 저장소의 `PNG-to-ICO-Converter` 폴더에 있습니다.

- 변경 사항은 이 폴더의 `CHANGELOG.md`에서 `[Unreleased]` 섹션에 쌓아 두었다가, 릴리스할 때 버전 번호로 바꿉니다.
- 릴리스 전에 `APP_VERSION`과 CHANGELOG의 버전을 똑같이 맞춥니다. 다르면 릴리스 빌드가 멈춥니다.

### 릴리스 (GitHub Actions 자동 빌드)
| 경우 | 방법 | 태그 | 릴리스 제목 |
|---|---|---|---|
| 이 도구만 | `png-to-ico-converter/v1.0.0` 태그 푸시 | `png-to-ico-converter/v1.0.0` | `PNG to ICO Converter v1.0.0` |
| 여러 도구를 한 번에 (버전이 같을 때) | Actions 탭 → `Release` → `Run workflow`에서 도구 체크, 버전 입력 | `v1.0.0` | `ST-Python-Tools v1.0.0` |

수동 실행에서 도구를 하나만 체크하면 태그 푸시와 같은 단독 릴리스가 됩니다.
빌드 대상 목록은 저장소의 `.github/release-tools.json`, 워크플로는 `.github/workflows/release.yml`에 있습니다.

## 폴더 구조
| 경로 | 설명 | Git 포함 |
|---|---|---|
| `src/png_to_ico/model/` | PNG→ICO 변환 로직 (Qt와 무관) | O |
| `src/png_to_ico/viewmodel/` | 화면 상태 관리, 백그라운드 변환 작업 | O |
| `src/png_to_ico/view/Main.qml` | 화면 (QML, Windows 11 스타일) | O |
| `src/png_to_ico/__main__.py` | 진입점 | O |
| `src/png_to_ico/assets/app.ico` | 앱 아이콘 | O |
| `tools/make_icon.py` | 앱 아이콘 생성 스크립트 | O |
| `build.ps1`, `build.spec` | exe 빌드 스크립트와 PyInstaller 설정 (쓰지 않는 Qt 구성 요소 제외) | O |
| `requirements.txt` | 의존성 목록 (Pillow, PySide6, PyInstaller) | O |
| `.venv/`, `build/`, `dist/` | 가상환경·빌드 결과물 | X |

## 사용한 라이브러리
- [Pillow](https://python-pillow.github.io/): 이미지 처리·ICO 저장 (MIT-CMU)
- [PySide6](https://doc.qt.io/qtforpython-6/): Qt6 GUI (LGPL-3.0)
- [PyInstaller](https://github.com/pyinstaller/pyinstaller): exe 패키징
