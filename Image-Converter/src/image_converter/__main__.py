"""진입점: 명령줄(또는 exe에 끌어다 놓은) 파일은 목록에 자동으로 추가한다."""

import logging
import sys
from pathlib import Path

from PySide6.QtCore import QPoint
from PySide6.QtGui import QGuiApplication, QIcon, QWindow
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtQuickControls2 import QQuickStyle

from image_converter import APP_ICON, APP_NAME, APP_VERSION, MAIN_QML
from image_converter.model import settings_store
from image_converter.model.settings_store import AppSettings
from image_converter.viewmodel.main_viewmodel import MainViewModel


def _on_screen(position: tuple[int, int] | None) -> bool:
    """모니터 구성이 바뀌어 창이 화면 밖에 놓이는 일을 막는다."""
    return position is not None and any(
        screen.availableGeometry().contains(QPoint(*position)) for screen in QGuiApplication.screens()
    )


def _save_settings(window: QWindow, vm: MainViewModel, previous: AppSettings) -> None:
    """저장할 수 없는 값(잘못된 이름 규칙, 최소화된 창의 위치)은 이전 값을 유지한다."""
    output = vm.output_settings
    position = (window.x(), window.y())
    try:
        settings_store.save(
            AppSettings(
                previous.output if output.problem() else output,
                position if _on_screen(position) else previous.window_position,
            )
        )
    except OSError:
        logging.exception("설정을 저장하지 못했습니다")


def main() -> int:
    QQuickStyle.setStyle("FluentWinUI3")
    app = QGuiApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(APP_VERSION)
    app.setWindowIcon(QIcon(str(APP_ICON)))

    vm = MainViewModel()
    try:
        settings = settings_store.load()
    except ValueError as e:
        settings = AppSettings()
        vm.append_log(str(e))
    vm.output_settings = settings.output
    vm.add_files([Path(arg) for arg in sys.argv[1:]])

    properties: dict = {"vm": vm, "appName": APP_NAME, "appVersion": APP_VERSION}
    if _on_screen(settings.window_position):
        properties["x"], properties["y"] = settings.window_position
    engine = QQmlApplicationEngine()
    engine.setInitialProperties(properties)
    engine.load(MAIN_QML)
    if not engine.rootObjects():
        return 1  # QML 오류는 엔진이 이미 콘솔에 출력함
    exit_code = app.exec()
    _save_settings(engine.rootObjects()[0], vm, settings)
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
