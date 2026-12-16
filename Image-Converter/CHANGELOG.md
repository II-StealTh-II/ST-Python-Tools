# 변경 기록

## [Unreleased]
### 추가
- 이미지와 PDF를 여러 포맷으로 변환하는 Windows 프로그램 `Image Converter.exe` (기존 `PDF to PNG Converter`와 `PNG to ICO Converter`를 하나로 합침)
- 입력: PNG, APNG, JPG, WebP, AVIF, HEIC, GIF, BMP, ICO, PDF
- 출력: PNG, JPG, WebP, AVIF, HEIC, GIF, APNG, BMP, ICO, PDF
- 움직이는 이미지를 GIF·APNG·WebP·AVIF끼리 변환할 때 움직임과 프레임 시간 유지
- 이미지와 PDF를 목록 순서대로 PDF 하나로 합치기, 순서 바꾸기(▲▼)
- 목록의 파일이 모두 같은 확장자면 그 포맷은 고를 수 없음 (PDF끼리는 합치기만 가능)
- 고른 포맷에 필요한 설정만 표시 (PDF 해상도, 품질, 아이콘 크기)
- 변환 로직 테스트(`tests/`)

### 변경
- 같은 이름의 파일이 있으면 덮어쓰지 않고 `이름 (2)`처럼 번호를 붙여 저장 (기존 두 도구는 덮어씀)
