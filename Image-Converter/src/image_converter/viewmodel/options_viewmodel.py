"""변환 설정(포맷, 해상도, 품질, 아이콘 크기, 합치기)을 QML에 속성으로 공개한다."""

from pathlib import Path

from PySide6.QtCore import Property, QObject, Signal, Slot

from image_converter.model import formats, ico_writer
from image_converter.model.converter import DEFAULT_DPI, DEFAULT_QUALITY, DPI_CHOICES, Options, is_pdf
from image_converter.model.output import OutputSettings


class OptionsViewModel(QObject):
    changed = Signal()

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._format = formats.PNG
        self._dpi = DEFAULT_DPI
        self._quality = DEFAULT_QUALITY
        self._lossless = False
        self._sizes: set[int] = set(ico_writer.DEFAULT_SIZES)
        self._merge = False
        self._sources: tuple[Path, ...] = ()

    def to_options(self, output: OutputSettings) -> Options:
        return Options(self._format, output, self._dpi, self._quality, self._lossless, tuple(sorted(self._sizes)))

    def set_sources(self, sources: list[Path]) -> None:
        """파일 목록이 바뀌면 고를 수 있는 포맷을 다시 정한다."""
        self._sources = tuple(sources)
        self.changed.emit()

    def _blocked(self, fmt: formats.OutputFormat) -> bool:
        """목록의 파일이 모두 fmt와 같은 확장자면 고를 수 없다. 여러 확장자가 섞이면 제한하지 않는다."""
        if fmt is formats.PDF and len(self._sources) > 1:
            return False  # PDF끼리도 하나로 합칠 수 있다
        return bool(self._sources) and all(formats.is_same_format(path, fmt) for path in self._sources)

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

    def _get_lossless(self) -> bool:
        return self._lossless

    def _set_lossless(self, lossless: bool) -> None:
        self._lossless = lossless
        self.changed.emit()

    def _get_can_be_lossless(self) -> bool:
        return self._format.lossless

    def _get_merge_checked(self) -> bool:
        return self._merge or self._get_merge_required()

    def _set_merge_checked(self, merge: bool) -> None:
        self._merge = merge
        self.changed.emit()

    def _get_merging(self) -> bool:
        return self._format is formats.PDF and self._get_merge_checked()

    def _get_merge_required(self) -> bool:
        """PDF만 있으면 PDF로 바꾸는 일은 합칠 때만 의미가 있다."""
        return bool(self._sources) and all(is_pdf(path) for path in self._sources)

    def _get_blocked_formats(self) -> list[int]:
        return [i for i, fmt in enumerate(formats.OUTPUT_FORMATS) if self._blocked(fmt)]

    def _get_is_pdf(self) -> bool:
        return self._format is formats.PDF

    def _get_is_ico(self) -> bool:
        return self._format is formats.ICO

    def _get_uses_quality(self) -> bool:
        return self._format.quality

    def _get_problem(self) -> str:
        """지금 설정으로 변환할 수 없는 이유. 문제가 없으면 빈 문자열."""
        if self._blocked(self._format):
            return f"목록에 {self._sources[0].suffix.lower()} 파일만 있어 {self._format.name}로 변환할 수 없습니다"
        if self._format is formats.ICO and not self._sizes:
            return "크기를 하나 이상 고르세요"
        return ""

    def _get_valid(self) -> bool:
        return not self._get_problem()

    def _get_available_sizes(self) -> list[int]:
        return list(ico_writer.AVAILABLE_SIZES)

    def _get_selected_sizes(self) -> list[int]:
        return sorted(self._sizes)

    formatNames = Property("QVariantList", _get_format_names, constant=True)
    formatIndex = Property(int, _get_format_index, _set_format_index, notify=changed)
    dpiChoices = Property("QVariantList", _get_dpi_choices, constant=True)
    dpiIndex = Property(int, _get_dpi_index, _set_dpi_index, notify=changed)
    quality = Property(int, _get_quality, _set_quality, notify=changed)
    lossless = Property(bool, _get_lossless, _set_lossless, notify=changed)
    canBeLossless = Property(bool, _get_can_be_lossless, notify=changed)
    mergeChecked = Property(bool, _get_merge_checked, _set_merge_checked, notify=changed)
    merging = Property(bool, _get_merging, notify=changed)  # 합치기가 실제로 적용되는 상태
    mergeRequired = Property(bool, _get_merge_required, notify=changed)
    blockedFormats = Property("QVariantList", _get_blocked_formats, notify=changed)
    problem = Property(str, _get_problem, notify=changed)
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
