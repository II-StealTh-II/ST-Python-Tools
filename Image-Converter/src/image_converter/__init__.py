"""이미지와 PDF를 여러 포맷으로 변환하는 Qt6 GUI 프로그램."""

from pathlib import Path

APP_NAME = "Image Converter"
APP_VERSION = "1.1.0"
APP_ICON = Path(__file__).parent / "assets" / "app.ico"
MAIN_QML = Path(__file__).parent / "view" / "Main.qml"
