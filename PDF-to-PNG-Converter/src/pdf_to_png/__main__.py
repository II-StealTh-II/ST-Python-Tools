"""진입점: 명령줄(또는 exe에 끌어다 놓은) PDF는 목록에 자동으로 추가한다."""

import sys
from pathlib import Path

from PySide6.QtGui import QGuiApplication, QIcon
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtQuickControls2 import QQuickStyle

from pdf_to_png import APP_ICON, APP_NAME, APP_VERSION
from pdf_to_png.viewmodel.main_viewmodel import MainViewModel

MAIN_QML = Path(__file__).parent / "view" / "Main.qml"


def main() -> int:
    QQuickStyle.setStyle("FluentWinUI3")
    app = QGuiApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(APP_VERSION)
    app.setWindowIcon(QIcon(str(APP_ICON)))

    vm = MainViewModel()
    vm.add_files([Path(arg) for arg in sys.argv[1:]])
    engine = QQmlApplicationEngine()
    engine.setInitialProperties({"vm": vm, "appName": APP_NAME, "appVersion": APP_VERSION})
    engine.load(MAIN_QML)
    if not engine.rootObjects():
        return 1  # QML 오류는 엔진이 이미 콘솔에 출력함
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
