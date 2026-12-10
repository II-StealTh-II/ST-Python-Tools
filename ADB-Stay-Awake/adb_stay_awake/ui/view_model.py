"""화면 상태와 동작을 관리합니다."""

from PySide6.QtCore import QObject, Signal

from adb_stay_awake.data.adb_repository import AdbError, AdbRepository

VALUE_ON = "2"  # USB로 연결된 동안만 화면 켜짐 유지
VALUE_OFF = "0"

STATE_TEXT = {
    "0": "꺼짐",
    "1": "켜짐 (AC 충전)",
    "2": "켜짐 (USB)",
    "4": "켜짐 (무선 충전)",
    "7": "켜짐 (모든 충전 방식)",
}


class MainViewModel(QObject):
    devices_changed = Signal(list)
    state_changed = Signal(str)
    error_occurred = Signal(str)

    def __init__(self, repository: AdbRepository) -> None:
        super().__init__()
        self._repository = repository
        self._serial: str | None = None

    def refresh_devices(self) -> None:
        if not self._repository.is_available():
            self.error_occurred.emit("adb를 찾을 수 없습니다. Android SDK platform-tools 경로를 PATH에 추가하세요.")
            return
        try:
            devices = self._repository.list_devices()
        except AdbError as error:
            self.error_occurred.emit(str(error))
            return
        self.devices_changed.emit(devices)
        if not devices:
            self._serial = None
            self.state_changed.emit("연결된 기기 없음")

    def select_device(self, serial: str) -> None:
        self._serial = serial or None
        self.refresh_state()

    def refresh_state(self) -> None:
        if self._serial is None:
            return
        try:
            value = self._repository.get_stay_on(self._serial)
        except AdbError as error:
            self.error_occurred.emit(str(error))
            return
        self.state_changed.emit(STATE_TEXT.get(value, f"켜짐 (값: {value})"))

    def turn_on(self) -> None:
        self._apply(VALUE_ON)

    def turn_off(self) -> None:
        self._apply(VALUE_OFF)

    def _apply(self, value: str) -> None:
        if self._serial is None:
            self.error_occurred.emit("기기를 먼저 선택하세요.")
            return
        try:
            self._repository.set_stay_on(self._serial, value)
        except AdbError as error:
            self.error_occurred.emit(str(error))
            return
        self.refresh_state()
