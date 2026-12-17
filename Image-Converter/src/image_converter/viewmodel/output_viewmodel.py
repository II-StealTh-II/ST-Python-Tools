"""저장 위치와 파일 이름 규칙을 QML에 속성으로 공개한다."""

from dataclasses import replace
from pathlib import Path

from PySide6.QtCore import Property, QObject, Signal

from image_converter.model.output import TOKENS, Location, OutputSettings

_LOCATIONS = tuple(Location)


class OutputViewModel(QObject):
    changed = Signal()

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._settings = OutputSettings()

    @property
    def settings(self) -> OutputSettings:
        return self._settings

    @settings.setter
    def settings(self, settings: OutputSettings) -> None:
        self._settings = settings
        self.changed.emit()

    def set_custom_folder(self, folder: Path) -> None:
        self._update(location=Location.CUSTOM, custom_folder=folder)

    def _update(self, **changes: object) -> None:
        self.settings = replace(self._settings, **changes)

    # --- QML 속성 ---
    def _get_locations(self) -> list[str]:
        return [location.value for location in _LOCATIONS]

    def _get_location_index(self) -> int:
        return _LOCATIONS.index(self._settings.location)

    def _set_location_index(self, index: int) -> None:
        self._update(location=_LOCATIONS[index])

    def _get_is_custom(self) -> bool:
        return self._settings.location is Location.CUSTOM

    def _get_custom_folder(self) -> str:
        return str(self._settings.custom_folder or "")

    def _get_subfolder(self) -> str:
        return self._settings.subfolder

    def _set_subfolder(self, subfolder: str) -> None:
        self._update(subfolder=subfolder)

    def _get_tokens(self) -> list[str]:
        return list(TOKENS)

    def _get_pattern(self) -> str:
        return self._settings.pattern

    def _set_pattern(self, pattern: str) -> None:
        self._update(pattern=pattern)

    def _get_problem(self) -> str:
        return self._settings.problem()

    locations = Property("QVariantList", _get_locations, constant=True)
    locationIndex = Property(int, _get_location_index, _set_location_index, notify=changed)
    isCustom = Property(bool, _get_is_custom, notify=changed)
    customFolder = Property(str, _get_custom_folder, notify=changed)
    subfolder = Property(str, _get_subfolder, _set_subfolder, notify=changed)
    tokens = Property("QVariantList", _get_tokens, constant=True)
    pattern = Property(str, _get_pattern, _set_pattern, notify=changed)
    problem = Property(str, _get_problem, notify=changed)
