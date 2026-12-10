"""PNG 이미지를 다중 해상도 ICO 아이콘으로 변환하는 Qt6 GUI 프로그램."""

from pathlib import Path

APP_NAME = "PNG to ICO Converter"
APP_VERSION = "1.0.0"
APP_ICON = Path(__file__).parent / "assets" / "app.ico"
MAIN_QML = Path(__file__).parent / "view" / "Main.qml"
