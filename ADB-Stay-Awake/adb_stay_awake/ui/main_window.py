"""메인 창 화면을 구성합니다."""

from PySide6.QtWidgets import (
    QComboBox,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from adb_stay_awake import APP_NAME, APP_VERSION
from adb_stay_awake.ui.view_model import MainViewModel


class MainWindow(QWidget):
    def __init__(self, view_model: MainViewModel) -> None:
        super().__init__()
        self._view_model = view_model
        self.setWindowTitle(f"{APP_NAME} v{APP_VERSION}")
        self.setMinimumWidth(340)

        self._device_combo = QComboBox()
        refresh_button = QPushButton("새로고침")
        self._state_label = QLabel("-")
        on_button = QPushButton("켜기 (USB)")
        off_button = QPushButton("끄기")

        device_row = QHBoxLayout()
        device_row.addWidget(QLabel("기기:"))
        device_row.addWidget(self._device_combo, 1)
        device_row.addWidget(refresh_button)

        button_row = QHBoxLayout()
        button_row.addWidget(on_button)
        button_row.addWidget(off_button)

        layout = QVBoxLayout(self)
        layout.addLayout(device_row)
        layout.addWidget(self._state_label)
        layout.addLayout(button_row)

        refresh_button.clicked.connect(view_model.refresh_devices)
        on_button.clicked.connect(view_model.turn_on)
        off_button.clicked.connect(view_model.turn_off)
        self._device_combo.currentTextChanged.connect(view_model.select_device)

        view_model.devices_changed.connect(self._show_devices)
        view_model.state_changed.connect(lambda text: self._state_label.setText(f"화면 켜짐 상태 유지: {text}"))
        view_model.error_occurred.connect(lambda message: QMessageBox.warning(self, "오류", message))

    def _show_devices(self, devices: list[str]) -> None:
        self._device_combo.clear()
        self._device_combo.addItems(devices)
