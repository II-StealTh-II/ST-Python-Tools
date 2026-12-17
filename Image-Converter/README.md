# Image Converter

이미지와 PDF를 **원하는 포맷으로 변환**하고, 여러 파일을 **PDF 하나로 합치는** Windows 프로그램입니다.

## 다운로드
[Releases](https://github.com/II-StealTh-II/ST-Python-Tools/releases) 페이지에서 제목이 `Image Converter`로 시작하는 릴리스의 `Image Converter.exe`를 받으세요.
설치 없이 바로 실행되며, Python이 없어도 됩니다.

## 지원 포맷
| 포맷 | 입력 | 출력 | 비고 |
|---|:-:|:-:|---|
| PNG | O | O | |
| JPG | O | O | 투명한 부분은 흰색 |
| WebP | O | O | |
| AVIF | O | O | |
| HEIC | O | O | 아이폰 사진 |
| ICO | O | O | 16~512 픽셀 중 담을 크기 선택 |
| PDF | O | O | 이미지로 변환할 때 100~400 DPI 선택 |

## 사용법
1. 파일을 창에 **끌어다 놓거나** `파일 추가…`로 고릅니다. 여러 포맷을 섞어 담아도 됩니다.
2. **변환 포맷**, **파일 이름 규칙**, **저장 위치**를 고릅니다. 포맷에 따라 해상도, 품질, 아이콘 크기 설정이 나타납니다.
3. `변환 시작`을 누릅니다. 도중에 `취소`할 수 있습니다.
4. `변환이 끝나면 결과 폴더 열기`가 켜져 있으면 결과 폴더를 최대 5개까지 엽니다.

파일을 `Image Converter.exe`(또는 바로가기)에 끌어다 놓으면 목록에 담긴 채로 창이 열립니다.

목록의 파일을 더블클릭하면 기본 연결 앱으로 열립니다. 우클릭하면 `열기`와 `폴더 열기`(원본이 있는 폴더)를 고를 수 있습니다.
Ctrl+클릭, Shift+클릭, Ctrl+A로 여러 파일을 선택하고 우클릭 메뉴나 Enter로 한꺼번에 열 수 있습니다. 10개가 넘으면 먼저 확인합니다.
`목록에서 제거`나 Delete 키는 선택한 파일을 목록에서만 빼고, 원본 파일은 지우지 않습니다.

### 무손실
색과 화질을 원본과 똑같이 유지하려면 `무손실`을 켭니다. 스크린샷, 로고, 글자가 많은 이미지에 알맞고, 사진은 용량이 크게 늘 수 있습니다.

| 포맷 | 무손실 |
|---|---|
| PNG | 항상 무손실 |
| ICO | 압축은 항상 무손실 (크기는 줄어듦) |
| WebP, AVIF, HEIC | 선택 가능 |
| PDF | 선택 가능. 끄면 WebP·AVIF·HEIC와 색·방향을 바꿔야 하는 JPG를 JPG(품질 95)로 담습니다. PNG와 일반 JPG는 항상 원본 화질로 담습니다 |
| JPG | 불가능 |

손실로 저장하면 색 정보가 절반 해상도로 줄어 얇은 색 선이나 작은 글자의 색이 옅어질 수 있습니다. 품질을 100으로 올려도 이 점은 같습니다.
색 프로필이 들어 있는 이미지는 무손실이어도 먼저 sRGB로 바꿔 저장합니다.
무손실 HEIC는 흔히 쓰지 않는 방식이라 열지 못하는 앱이 있을 수 있습니다. 다른 사람에게 보낼 때는 PNG나 무손실 WebP를 권장합니다.

### 파일 이름 규칙
아래 항목과 원하는 글자를 섞어 정합니다. 첫 번째 파일의 결과 이름이 바로 아래에 미리 표시됩니다.

| 항목 | 내용 | 예 |
|---|---|---|
| `{이름}` | 원본 이름 (기본값) | `사진` |
| `{날짜}` | 변환한 날짜 | `20261216` |
| `{번호}` | 목록 순서 | `01` |

예를 들어 `{날짜}_{이름}`은 `20261216_사진.webp`가 됩니다.

### 저장 위치
- **하위 폴더** (기본값): 원본이 있는 폴더 안에 폴더를 만들어 저장합니다. 폴더 이름은 바꿀 수 있으며 기본값은 `converted`입니다.
- **폴더 지정**: 고른 폴더 한 곳에 모두 저장합니다. 폴더를 바꾸려면 `폴더 지정`을 다시 고릅니다.

`폴더 열기`는 저장될 폴더를 탐색기로 엽니다. 폴더가 아직 없으면 안내 창이 표시됩니다.

### 설정 저장
파일 이름 규칙, 저장 위치, 창 위치는 프로그램을 닫을 때 저장되어 다음 실행 때 그대로 적용됩니다.
설정 파일은 `%LOCALAPPDATA%\Image-Converter\settings.json`이며, 지우면 기본값으로 돌아갑니다.

### 고를 수 없는 포맷
목록의 파일이 **모두 같은 확장자면 그 포맷은 고를 수 없습니다** (예: JPG만 있으면 JPG). 여러 확장자가 섞여 있으면 모든 포맷을 고를 수 있습니다.

- 섞여 있을 때 변환 포맷과 같은 파일도 건너뛰지 않고 새로 저장합니다. PDF는 그대로 복사합니다.
- PDF만 두 개 이상 있으면 `PDF`를 고를 수 있고, 이때는 항상 PDF 하나로 합칩니다.

### PDF 하나로 합치기
변환 포맷을 `PDF`로 고르고 `PDF 하나로 합치기`를 켜면, 목록의 이미지와 PDF를 **순서대로** 합칩니다.
순서는 ▲▼로 바꿉니다. 끄면 이미지마다 PDF가 하나씩 만들어집니다.

- 결과는 첫 번째 파일을 기준으로 정한 저장 위치에 `<결과 이름>_합본.pdf`로 저장됩니다.
- 입력 양식이 있는 PDF는 입력된 값이 그대로 보이게 고정되며, 합친 PDF에서는 양식을 다시 고칠 수 없습니다.
- 이미지는 비율 그대로 한 장이 한 페이지가 되며, 긴 변이 A4 길이(297mm)를 넘지 않게 줄여 배치합니다.
- 읽지 못하는 파일이 하나라도 있으면 저장하지 않고 어떤 파일인지 알려 줍니다.

### 결과물
- 이미지는 저장 위치에 `<결과 이름>.<확장자>`로 저장됩니다.
- PDF를 이미지로 바꾸면 `<결과 이름>_<포맷>` 폴더에 페이지마다 한 장씩 저장됩니다 (예: `문서_png\문서_01.png`).
- 같은 이름이 이미 있으면 덮어쓰지 않고 `사진 (2).png`처럼 번호를 붙입니다.

### 알아 둘 점
- 움직이는 이미지는 지원하지 않습니다. 움직이는 WebP·AVIF·PNG는 첫 프레임만 변환합니다.
- 이미지로 변환할 때 색은 sRGB로 맞추고, 촬영 정보(날짜·위치 등)는 저장하지 않습니다. JPG를 PDF에 담을 때는 원본 데이터를 그대로 넣을 수 있어 촬영 정보가 남을 수 있습니다.
- 암호가 걸린 PDF는 변환할 수 없습니다.

## 직접 빌드하기
필요한 것: Windows, Python 3.14

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\build.ps1
```

결과물은 `dist\Image Converter.exe`에 만들어집니다.

| 작업 | 명령 |
|---|---|
| 빌드 없이 실행 | `$env:PYTHONPATH='src'; .\.venv\Scripts\python.exe -m image_converter` |
| 테스트 | `$env:PYTHONPATH='src'; .\.venv\Scripts\python.exe -m unittest discover tests` |
| 앱 아이콘 다시 만들기 | `.\.venv\Scripts\python.exe tools\make_icon.py` |

## 릴리스 (GitHub Actions 자동 빌드)
1. `CHANGELOG.md`의 `[Unreleased]`를 버전 번호로 바꾸고 `APP_VERSION`과 똑같이 맞춥니다. 다르면 릴리스 빌드가 멈춥니다.
2. `image-converter/v1.1.0` 형식의 태그를 푸시합니다. 버전이 같은 여러 도구를 한 번에 올릴 때는 Actions 탭의 `Release`를 수동 실행합니다.

## 폴더 구조
| 경로 | 설명 |
|---|---|
| `src/image_converter/model/` | 포맷 정의, 읽기·쓰기, 변환 로직 (Qt와 무관) |
| `src/image_converter/viewmodel/` | 화면 상태 관리, 백그라운드 변환 작업 |
| `src/image_converter/view/` | 화면 (QML, Windows 11 스타일) |
| `tests/` | 변환 로직 테스트 |
| `tools/make_icon.py` | 앱 아이콘 생성 스크립트 |
| `build.ps1`, `build.spec` | exe 빌드 스크립트와 PyInstaller 설정 |

## 사용한 라이브러리
- [Pillow](https://python-pillow.github.io/): 이미지 처리 (MIT-CMU)
- [pillow-heif](https://github.com/bigcat88/pillow_heif): HEIC 읽기·쓰기
- [imagecodecs](https://github.com/cgohlke/imagecodecs): AVIF 무손실 저장 (BSD-3-Clause)
- [NumPy](https://numpy.org/): imagecodecs에 이미지 데이터 전달 (BSD-3-Clause)
- [pypdfium2](https://github.com/pypdfium2-team/pypdfium2): PDF 처리 (Apache-2.0 또는 BSD-3-Clause, PDFium 포함)
- [PySide6](https://doc.qt.io/qtforpython-6/): Qt6 GUI (LGPL-3.0)
- [PyInstaller](https://github.com/pyinstaller/pyinstaller): exe 패키징
