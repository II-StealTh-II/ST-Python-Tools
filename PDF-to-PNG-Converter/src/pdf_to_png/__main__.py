"""진입점: 명령줄(또는 exe에 끌어다 놓은) PDF는 목록에 자동으로 추가한다."""

import sys
from pathlib import Path

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from pdf_to_png import APP_ICON, APP_NAME, APP_VERSION
from pdf_to_png.view.main_window import MainWindow
from pdf_to_png.viewmodel.main_viewmodel import MainViewModel


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(APP_VERSION)
    app.setWindowIcon(QIcon(str(APP_ICON)))
    vm = MainViewModel()
    window = MainWindow(vm)
    vm.add_files([Path(arg) for arg in sys.argv[1:]])
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
