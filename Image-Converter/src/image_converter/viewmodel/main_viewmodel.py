"""메인 화면의 상태(파일 목록, 저장 위치, 진행 상황)를 QML에 속성으로 공개한다."""

from pathlib import Path

from PySide6.QtCore import Property, QObject, QUrl, Signal, Slot

from image_converter.model.converter import is_pdf
from image_converter.model.formats import INPUT_SUFFIXES
from image_converter.viewmodel.conversion_worker import ConversionWorker
from image_converter.viewmodel.options_viewmodel import OptionsViewModel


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
        self._options = OptionsViewModel(self)
        self.filesChanged.connect(lambda: self._options.set_sources(self._files))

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

    def _get_has_pdf(self) -> bool:
        return any(is_pdf(path) for path in self._files)

    def _get_options(self) -> QObject:
        return self._options

    def _get_name_filters(self) -> list[str]:
        return [f"이미지와 PDF ({' '.join(f'*{suffix}' for suffix in INPUT_SUFFIXES)})"]

    options = Property(QObject, _get_options, constant=True)
    nameFilters = Property("QVariantList", _get_name_filters, constant=True)
    hasPdf = Property(bool, _get_has_pdf, notify=filesChanged)
    files = Property("QVariantList", _get_files, notify=filesChanged)
    outputRoot = Property(str, _get_output_root, notify=outputRootChanged)
    busy = Property(bool, _get_busy, notify=busyChanged)
    progressDone = Property(int, _get_done, notify=progressChanged)
    progressTotal = Property(int, _get_total, notify=progressChanged)
    log = Property(str, _get_log, notify=logChanged)

    # --- QML 동작 ---
    def add_files(self, paths: list[Path]) -> None:
        for path in paths:
            if path.suffix.lower() not in INPUT_SUFFIXES or not path.is_file():
                self._append_log(f"건너뜀 · {path.name}: 지원하지 않는 파일입니다")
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

    @Slot(int, int)
    def move(self, index: int, offset: int) -> None:
        """합칠 순서를 바꾼다."""
        target = index + offset
        if 0 <= index < len(self._files) and 0 <= target < len(self._files):
            self._files[index], self._files[target] = self._files[target], self._files[index]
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
        if self._worker is not None or not self._files or not self._options.valid:
            return
        self._out_dirs = []
        self._log.clear()
        self.logChanged.emit()
        self._on_progress(0, 0)
        worker = ConversionWorker(
            list(self._files), self._options.to_options(self._output_root), self._options.merging
        )
        worker.progress.connect(self._on_progress)
        worker.message.connect(self._append_log)
        worker.folderReady.connect(self._out_dirs.append)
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
