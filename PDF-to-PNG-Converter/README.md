# PDF → PNG 변환기

PDF 파일을 **페이지마다 PNG 이미지 한 장씩**으로 변환하는 Windows 프로그램입니다.
팩스 앱으로 보낼 이미지처럼, PDF를 페이지별 이미지로 빠르게 만들 때 씁니다.

## 다운로드
[Releases](../../releases) 페이지에서 `PdfToPng.exe`를 받으세요.
설치 없이 바로 실행되며, Python이 없어도 됩니다.

## 사용법
| 방법 | 동작 |
|---|---|
| PDF를 `PdfToPng.exe`(또는 바로가기)에 **끌어다 놓기** | 바로 변환합니다. 여러 파일을 한꺼번에 놓아도 됩니다 |
| `PdfToPng.exe` **더블클릭** | 파일 선택 창이 열립니다 |

변환이 끝나면 결과 알림 창이 뜨고, 실패한 파일이 있으면 오류 창으로 알려 줍니다.

### 결과물 위치
PDF가 있는 폴더에 `<파일명>_png` 폴더가 만들어집니다.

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
- 해상도: **200 DPI** (A4 기준 1654×2339 픽셀)
- 색상: 원본 그대로(컬러)

200 DPI는 팩스의 고화질(Fine) 모드(204×196 DPI)와 비슷한 수준입니다.
흑백 변환이나 해상도 조정은 팩스 앱에서 처리하므로 따로 하지 않습니다.

## 바로가기 만들기
`PdfToPng.exe`를 원하는 폴더에 두고, 오른쪽 클릭 → **추가 옵션 표시 → 바로 가기 만들기**로 만든 바로가기를 바탕화면 등에 두면 됩니다.
바로가기에 PDF를 끌어다 놓아도 똑같이 동작합니다.

## 직접 빌드하기
필요한 것: Windows, Python 3.14

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\build.ps1
```

결과물은 `dist\PdfToPng.exe`에 만들어집니다.
해상도를 바꾸려면 `pdf_to_png.py`의 `DPI` 값을 고친 뒤 다시 빌드하세요.

## 폴더 구조
| 경로 | 설명 | Git 포함 |
|---|---|---|
| `pdf_to_png.py` | 변환 프로그램 소스 | O |
| `build.ps1` | exe 빌드 스크립트 | O |
| `requirements.txt` | 의존성 목록 (PyMuPDF, PyInstaller) | O |
| `README.md`, `CHANGELOG.md` | 문서 | O |
| `.venv/` | 가상환경 | X |
| `build/`, `dist/`, `*.spec` | 빌드 중간 파일·결과물 | X |
| `*.lnk` | 개인 바로가기 | X |

## 사용한 라이브러리
- [PyMuPDF](https://github.com/pymupdf/PyMuPDF): PDF 렌더링 (AGPL-3.0)
- [PyInstaller](https://github.com/pyinstaller/pyinstaller): exe 패키징
