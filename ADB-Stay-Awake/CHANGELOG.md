# 변경 기록

## [Unreleased]
### 수정
- 프로젝트 폴더를 옮긴 뒤에도 빌드되도록 `scripts/build.ps1`이 pip와 PyInstaller를 `python.exe -m`으로 실행

## [1.0.0] - 2026-12-10
### 추가
- ADB로 연결된 기기의 "화면 켜짐 상태 유지"를 켜고 끄는 Qt6(PySide6) GUI 프로그램 `ADB Stay Awake`
- 기기 선택·새로고침, 현재 상태 표시, `켜기 (USB)`/`끄기` 버튼
- adb 미설치·명령 실패·응답 시간 초과(10초) 시 오류 창 표시
- 단일 실행 파일 빌드 스크립트(`scripts/build.ps1`, 결과물 `dist\ADB Stay Awake.exe`)
- 앱 아이콘 (exe와 창에 적용, `scripts/make_icon.py`로 생성)
- 창 제목에 버전 표시 (`ADB Stay Awake v1.0.0`, 버전은 `adb_stay_awake/__init__.py`의 `APP_VERSION`)
