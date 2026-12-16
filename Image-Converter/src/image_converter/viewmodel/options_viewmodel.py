"""변환 설정(포맷, 해상도, 품질, 아이콘 크기, 합치기)을 QML에 속성으로 공개한다."""

from pathlib import Path

from PySide6.QtCore import Property, QObject, Signal, Slot

from image_converter.model import formats, ico_writer
from image_converter.model.converter import DEFAULT_DPI, DEFAULT_QUALITY, DPI_CHOICES, Options


class OptionsViewModel(QObject):
    changed = Signal()

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._format = formats.PNG
        self._dpi = DEFAULT_DPI
        self._quality = DEFAULT_QUALITY
        self._sizes: set[int] = set(ico_writer.DEFAULT_SIZES)
        self._merge = False

    def to_options(self, output_root: Path | None) -> Options:
        return Options(self._format, output_root, self._dpi, self._quality, tuple(sorted(self._sizes)))

    # --- QML 속성 ---
    def _get_format_names(self) -> list[str]:
        return [fmt.name for fmt in formats.OUTPUT_FORMATS]

    def _get_format_index(self) -> int:
        return formats.OUTPUT_FORMATS.index(self._format)

    def _set_format_index(self, index: int) -> None:
        self._format = formats.OUTPUT_FORMATS[index]
        self.changed.emit()

    def _get_dpi_choices(self) -> list[str]:
        return [f"{dpi} DPI" for dpi in DPI_CHOICES]

    def _get_dpi_index(self) -> int:
        return DPI_CHOICES.index(self._dpi)

    def _set_dpi_index(self, index: int) -> None:
        self._dpi = DPI_CHOICES[index]
        self.changed.emit()

    def _get_quality(self) -> int:
        return self._quality

    def _set_quality(self, quality: int) -> None:
        self._quality = quality
        self.changed.emit()

    def _get_merge_checked(self) -> bool:
        return self._merge

    def _set_merge_checked(self, merge: bool) -> None:
        self._merge = merge
        self.changed.emit()

    def _get_merging(self) -> bool:
        return self._merge and self._format is formats.PDF

    def _get_is_pdf(self) -> bool:
        return self._format is formats.PDF

    def _get_is_ico(self) -> bool:
        return self._format is formats.ICO

    def _get_uses_quality(self) -> bool:
        return self._format.quality

    def _get_valid(self) -> bool:
        return self._format is not formats.ICO or bool(self._sizes)

    def _get_available_sizes(self) -> list[int]:
        return list(ico_writer.AVAILABLE_SIZES)

    def _get_selected_sizes(self) -> list[int]:
        return sorted(self._sizes)

    formatNames = Property("QVariantList", _get_format_names, constant=True)
    formatIndex = Property(int, _get_format_index, _set_format_index, notify=changed)
    dpiChoices = Property("QVariantList", _get_dpi_choices, constant=True)
    dpiIndex = Property(int, _get_dpi_index, _set_dpi_index, notify=changed)
    quality = Property(int, _get_quality, _set_quality, notify=changed)
    mergeChecked = Property(bool, _get_merge_checked, _set_merge_checked, notify=changed)
    merging = Property(bool, _get_merging, notify=changed)  # 합치기가 실제로 적용되는 상태
    isPdf = Property(bool, _get_is_pdf, notify=changed)
    isIco = Property(bool, _get_is_ico, notify=changed)
    usesQuality = Property(bool, _get_uses_quality, notify=changed)
    valid = Property(bool, _get_valid, notify=changed)
    availableSizes = Property("QVariantList", _get_available_sizes, constant=True)
    selectedSizes = Property("QVariantList", _get_selected_sizes, notify=changed)

    # --- QML 동작 ---
    @Slot(int, bool)
    def setSizeSelected(self, size: int, selected: bool) -> None:
        if selected:
            self._sizes.add(size)
        else:
            self._sizes.discard(size)
        self.changed.emit()

    @Slot(str)
    def selectSizePreset(self, preset: str) -> None:
        """'default'(16~256), 'all'(16~512), 'none' 중 하나로 한꺼번에 고른다."""
        presets = {"default": ico_writer.DEFAULT_SIZES, "all": ico_writer.AVAILABLE_SIZES, "none": ()}
        self._sizes = set(presets[preset])
        self.changed.emit()
