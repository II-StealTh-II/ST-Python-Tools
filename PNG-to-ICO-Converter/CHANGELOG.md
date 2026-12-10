# 변경 기록

## [Unreleased]
### 추가
- PNG를 다중 해상도(16~256 픽셀, 10가지 크기) ICO 아이콘으로 변환하는 Qt6(PySide6) 기반 Windows 프로그램 `PNG to ICO Converter.exe`
  - 기존 tkinter 스크립트(`ico_convert.pyw`)를 옮겨 와 GUI를 새로 만듦
- 창에 PNG를 끌어다 놓거나 `파일 추가`로 여러 파일을 목록에 담아 한꺼번에 변환
- exe(또는 바로가기)에 PNG를 끌어다 놓으면 그 파일들이 목록에 담긴 채로 창이 열림
- 저장 위치 지정 (기본값은 PNG와 같은 폴더의 `<파일명>.ico`)
- 진행 막대, 결과 로그, 변환 취소, 끝난 뒤 결과 폴더 열기 (선택)
- 앱 아이콘 (`tools/make_icon.py`로 생성), 빌드 스크립트(`build.ps1`, `build.spec`, 쓰지 않는 Qt 구성 요소 제외)
- 화면은 QML(Qt Quick)과 Windows 11 스타일(FluentWinUI3)로 구성: 카드형 영역, 빈 목록 안내, 파일 수 표시, 목록 항목마다 ✕ 삭제 버튼
- 창 크기 고정 (620×640)

### 변경
- 정사각형이 아닌 PNG는 늘리지 않고 투명 여백을 넣어 가운데에 맞춤 (기존에는 비율이 찌그러짐)
