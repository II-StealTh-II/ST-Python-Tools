import sys
from pathlib import Path

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from adb_stay_awake import APP_NAME, APP_VERSION
from adb_stay_awake.data.adb_repository import AdbRepository
from adb_stay_awake.ui.main_window import MainWindow
from adb_stay_awake.ui.view_model import MainViewModel


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(APP_VERSION)
    app.setWindowIcon(QIcon(str(Path(__file__).resolve().parent / "resources" / "app.ico")))
    view_model = MainViewModel(AdbRepository())
    window = MainWindow(view_model)
    window.show()
    view_model.refresh_devices()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
