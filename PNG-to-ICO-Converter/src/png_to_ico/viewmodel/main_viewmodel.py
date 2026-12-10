"""메인 화면의 상태(파일 목록, 저장 위치, 진행 상황)를 QML에 속성으로 공개한다."""

from pathlib import Path

from PySide6.QtCore import Property, QObject, QUrl, Signal, Slot

from png_to_ico.model import converter
from png_to_ico.viewmodel.conversion_worker import ConversionWorker


def _to_path(url: QUrl | str) -> Path:
    """QML이 넘기는 file:/// URL(또는 일반 경로)을 Path로 바꾼다."""
    qurl = QUrl(url)
    return Path(qurl.toLocalFile() if qurl.isLocalFile() else str(url))


class MainViewModel(QObject):
    filesChanged = Signal()
    outputRootChanged = Signal()
    busyChanged = Signal()
    progressChanged = Signal()
    logChanged = Signal()
    sizesChanged = Signal()
    conversionFinished = Signal(list)  # 결과 폴더 URL 문자열 목록

    def __init__(self) -> None:
        super().__init__()
        self._files: list[Path] = []
        self._output_root: Path | None = None
        self._worker: ConversionWorker | None = None
        self._out_dirs: list[Path] = []
        self._done = 0
        self._total = 0
        self._log: list[str] = []
        self._sizes: set[int] = set(converter.DEFAULT_SIZES)

    # --- QML 속성 ---
    def _get_files(self) -> list[dict]:
        return [{"name": p.name, "path": str(p)} for p in self._files]

    def _get_output_root(self) -> str:
        return str(self._output_root) if self._output_root else ""

    def _get_busy(self) -> bool:
        return self._worker is not None

    def _get_done(self) -> int:
        return self._done

    def _get_total(self) -> int:
        return self._total

    def _get_log(self) -> str:
        return "\n".join(self._log)

    def _get_available_sizes(self) -> list[int]:
        return list(converter.AVAILABLE_SIZES)

    def _get_selected_sizes(self) -> list[int]:
        return sorted(self._sizes)

    files = Property("QVariantList", _get_files, notify=filesChanged)
    outputRoot = Property(str, _get_output_root, notify=outputRootChanged)
    busy = Property(bool, _get_busy, notify=busyChanged)
    progressDone = Property(int, _get_done, notify=progressChanged)
    progressTotal = Property(int, _get_total, notify=progressChanged)
    log = Property(str, _get_log, notify=logChanged)
    availableSizes = Property("QVariantList", _get_available_sizes, constant=True)
    selectedSizes = Property("QVariantList", _get_selected_sizes, notify=sizesChanged)

    @Slot(int, bool)
    def setSizeSelected(self, size: int, selected: bool) -> None:
        if size not in converter.AVAILABLE_SIZES:
            return
        if selected:
            self._sizes.add(size)
        else:
            self._sizes.discard(size)
        self.sizesChanged.emit()

    @Slot(str)
    def selectSizePreset(self, preset: str) -> None:
        """'default'(16~256), 'all'(16~512), 'none' 중 하나로 한꺼번에 고른다."""
        presets = {
            "default": converter.DEFAULT_SIZES,
            "all": converter.AVAILABLE_SIZES,
            "none": (),
        }
        self._sizes = set(presets.get(preset, converter.DEFAULT_SIZES))
        self.sizesChanged.emit()

    # --- QML 동작 ---
    def add_files(self, paths: list[Path]) -> None:
        for path in paths:
            if path.suffix.lower() not in converter.INPUT_SUFFIXES or not path.is_file():
                self._append_log(f"건너뜀 · {path.name}: PNG 파일이 아닙니다")
            elif path not in self._files:
                self._files.append(path)
        self.filesChanged.emit()

    @Slot(list)
    def addUrls(self, urls: list) -> None:
        self.add_files([_to_path(u) for u in urls])

    @Slot(int)
    def removeAt(self, index: int) -> None:
        if 0 <= index < len(self._files):
            del self._files[index]
            self.filesChanged.emit()

    @Slot()
    def clearFiles(self) -> None:
        self._files.clear()
        self.filesChanged.emit()

    @Slot(QUrl)
    def setOutputRoot(self, url: QUrl) -> None:
        self._output_root = _to_path(url)
        self.outputRootChanged.emit()

    @Slot()
    def resetOutputRoot(self) -> None:
        self._output_root = None
        self.outputRootChanged.emit()

    @Slot()
    def start(self) -> None:
        if self._worker is not None or not self._files or not self._sizes:
            return
        self._out_dirs = []
        self._log.clear()
        self.logChanged.emit()
        self._on_progress(0, len(self._files))
        worker = ConversionWorker(list(self._files), self._output_root, sorted(self._sizes))
        worker.progress.connect(self._on_progress)
        worker.message.connect(self._append_log)
        worker.fileDone.connect(lambda target: self._out_dirs.append(target.parent))
        worker.finished.connect(self._on_finished)
        self._worker = worker
        self.busyChanged.emit()
        worker.start()

    @Slot()
    def cancel(self) -> None:
        if self._worker is not None:
            self._worker.requestInterruption()

    @Slot()
    def shutdown(self) -> None:
        """창을 닫을 때 진행 중인 작업을 멈추고 끝날 때까지 기다린다."""
        if self._worker is not None:
            self._worker.requestInterruption()
            self._worker.wait()

    # --- 내부 ---
    def _append_log(self, line: str) -> None:
        self._log.append(line)
        self.logChanged.emit()

    def _on_progress(self, done: int, total: int) -> None:
        self._done, self._total = done, total
        self.progressChanged.emit()

    def _on_finished(self) -> None:
        if self._worker is not None:
            self._worker.deleteLater()
        self._worker = None
        self.busyChanged.emit()
        dirs = dict.fromkeys(self._out_dirs)
        self.conversionFinished.emit([QUrl.fromLocalFile(str(d)).toString() for d in dirs])
