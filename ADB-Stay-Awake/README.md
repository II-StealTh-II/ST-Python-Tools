# ADB Stay Awake

ADB로 연결된 Android 기기의 개발자 옵션 **"화면 켜짐 상태 유지"**를 버튼 하나로 켜고 끄는 Windows 프로그램입니다.
ADB 작업 중에 기기 화면이 꺼지지 않게 할 때 씁니다.

## 다운로드
[Releases](https://github.com/II-StealTh-II/ST-Python-Tools/releases) 페이지에서 `ADB Stay Awake v1.0.0`처럼 제목이 `ADB Stay Awake`로 시작하는 릴리스, 또는 여러 도구를 함께 담은 `ST-Python-Tools v1.0.0` 릴리스의 `ADB Stay Awake.exe`를 받으세요.
설치 없이 바로 실행되며, Python이 없어도 됩니다.

## 사용법
`ADB Stay Awake.exe`를 실행하면 창이 열립니다.

1. **기기**에서 대상 기기를 고릅니다. 기기를 새로 연결했다면 `새로고침`을 누릅니다.
2. `켜기 (USB)`를 누르면 USB로 연결된 동안 화면이 꺼지지 않습니다.
3. 작업이 끝나면 `끄기`를 누릅니다.

현재 상태는 창 가운데에 `화면 켜짐 상태 유지: 꺼짐 / 켜짐 (USB)`처럼 표시되며, 버튼을 누를 때마다 기기에서 다시 읽어 옵니다.

### 동작 방식
아래 adb 명령을 대신 실행합니다.

| 버튼 | 명령 |
|---|---|
| 켜기 (USB) | `adb shell settings put global stay_on_while_plugged_in 2` |
| 끄기 | `adb shell settings put global stay_on_while_plugged_in 0` |

`adb`가 PATH에 있어야 합니다. 기기에서 USB 디버깅이 켜져 있어야 합니다.
adb를 찾지 못하거나, 명령이 실패하거나, 10초 안에 응답이 없으면 오류 창을 띄웁니다.

## 직접 빌드하기
필요한 것: Windows, Python 3.14

의존성은 프로젝트 폴더의 가상환경(`.venv`)에만 설치합니다.

```powershell
python -m venv .venv
.\scripts\build.ps1
```

`build.ps1`이 `requirements-dev.txt`의 의존성을 `.venv`에 설치한 뒤 빌드합니다.
결과물은 `dist\ADB Stay Awake.exe`에 만들어지고, 빌드 중간 파일은 `%LOCALAPPDATA%\ADB-Stay-Awake\build`에 저장됩니다.
개발 중에는 빌드 없이 `.\.venv\Scripts\python.exe -m adb_stay_awake`로 바로 실행할 수 있습니다.

### 앱 아이콘 다시 만들기
아이콘은 `scripts/make_icon.py`가 코드로 그립니다. 디자인을 고친 뒤 아래 명령으로 `adb_stay_awake/resources/app.ico`를 다시 만들고 빌드하세요.

```powershell
.\.venv\Scripts\python.exe scripts\make_icon.py
```

## 버전 관리
이 프로젝트는 여러 도구를 함께 담는 [ST-Python-Tools](https://github.com/II-StealTh-II/ST-Python-Tools) 저장소의 `ADB-Stay-Awake` 폴더에 있습니다.

- 변경 사항은 이 폴더의 `CHANGELOG.md`에서 `[Unreleased]` 섹션에 쌓아 두었다가, 릴리스할 때 버전 번호로 바꿉니다.
- 릴리스 전에 `APP_VERSION`과 CHANGELOG의 버전을 똑같이 맞춥니다. 다르면 릴리스 빌드가 멈춥니다.

### 릴리스 (GitHub Actions 자동 빌드)
| 경우 | 방법 | 태그 | 릴리스 제목 |
|---|---|---|---|
| 이 도구만 | `adb-stay-awake/v1.0.0` 태그 푸시 | `adb-stay-awake/v1.0.0` | `ADB Stay Awake v1.0.0` |
| 여러 도구를 한 번에 (버전이 같을 때) | Actions 탭 → `Release` → `Run workflow`에서 도구 체크, 버전 입력 | `v1.0.0` | `ST-Python-Tools v1.0.0` |

수동 실행에서 도구를 하나만 체크하면 태그 푸시와 같은 단독 릴리스가 됩니다.
빌드 대상 목록은 저장소의 `.github/release-tools.json`, 워크플로는 `.github/workflows/release.yml`에 있습니다.

## 폴더 구조
| 경로 | 설명 | Git 포함 |
|---|---|---|
| `adb_stay_awake/data/` | adb 명령 호출 | O |
| `adb_stay_awake/ui/view_model.py` | 화면 상태·동작 관리 | O |
| `adb_stay_awake/ui/main_window.py` | Qt 창 | O |
| `adb_stay_awake/__main__.py` | 진입점 | O |
| `adb_stay_awake/resources/app.ico` | 앱 아이콘 | O |
| `scripts/make_icon.py` | 앱 아이콘 생성 스크립트 | O |
| `scripts/build.ps1`, `scripts/run.py` | exe 빌드 스크립트와 빌드용 진입점 | O |
| `requirements.txt` | 실행 의존성 (PySide6-Essentials) | O |
| `requirements-dev.txt` | 빌드 의존성 (PyInstaller) | O |
| `README.md`, `CHANGELOG.md` | 문서 | O |
| `.venv/` | 가상환경 | X |
| `dist/` | 빌드 결과물 | X |

## 사용한 라이브러리
- [PySide6](https://doc.qt.io/qtforpython-6/): Qt6 GUI (LGPL-3.0)
- [PyInstaller](https://github.com/pyinstaller/pyinstaller): exe 패키징
