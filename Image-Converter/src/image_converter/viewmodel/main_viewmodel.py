"""메인 화면의 상태(파일 목록, 저장 위치, 진행 상황)를 QML에 속성으로 공개한다."""

from pathlib import Path

from PySide6.QtCore import Property, QObject, QUrl, Signal, Slot

from image_converter.model.converter import is_pdf, result_name
from image_converter.model.formats import INPUT_SUFFIXES
from image_converter.model.output import Location, OutputSettings
from image_converter.viewmodel.conversion_worker import ConversionWorker
from image_converter.viewmodel.options_viewmodel import OptionsViewModel
from image_converter.viewmodel.output_viewmodel import OutputViewModel


def _to_path(url: QUrl | str) -> Path:
    """QML이 넘기는 file:/// URL(또는 일반 경로)을 Path로 바꾼다."""
    qurl = QUrl(url)
    return Path(qurl.toLocalFile() if qurl.isLocalFile() else str(url))


class MainViewModel(QObject):
    filesChanged = Signal()
    previewChanged = Signal()
    busyChanged = Signal()
    progressChanged = Signal()
    logChanged = Signal()
    conversionFinished = Signal(list)  # 결과 폴더 URL 문자열 목록

    def __init__(self) -> None:
        super().__init__()
        self._files: list[Path] = []
        self._worker: ConversionWorker | None = None
        self._out_dirs: list[Path] = []
        self._done = 0
        self._total = 0
        self._log: list[str] = []
        self._options = OptionsViewModel(self)
        self._output = OutputViewModel(self)
        for signal in (self.filesChanged, self._options.changed, self._output.changed):
            signal.connect(self.previewChanged)
        self.filesChanged.connect(lambda: self._options.set_sources(self._files))

    @property
    def output_settings(self) -> OutputSettings:
        return self._output.settings

    @output_settings.setter
    def output_settings(self, settings: OutputSettings) -> None:
        self._output.settings = settings

    # --- QML 속성 ---
    def _get_files(self) -> list[dict]:
        return [
            {
                "name": p.name,
                "path": str(p),
                "url": QUrl.fromLocalFile(str(p)).toString(),
                "folderUrl": QUrl.fromLocalFile(str(p.parent)).toString(),
            }
            for p in self._files
        ]

    def _get_output(self) -> QObject:
        return self._output

    def _get_preview(self) -> str:
        source = self._files[0] if self._files else Path("사진.png")
        number = "1".zfill(len(str(len(self._files))))
        options = self._options.to_options(self.output_settings)
        name = result_name(source, options, "1" if self._options.merging else number, self._options.merging)
        is_subfolder = options.output.location is Location.SUBFOLDER
        return f"{options.output.folder_for(source).name}\\{name}" if is_subfolder else name

    def _get_can_open_folder(self) -> bool:
        settings = self.output_settings
        return not settings.problem() and (settings.location is Location.CUSTOM or bool(self._files))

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
    output = Property(QObject, _get_output, constant=True)
    preview = Property(str, _get_preview, notify=previewChanged)
    canOpenFolder = Property(bool, _get_can_open_folder, notify=previewChanged)
    busy = Property(bool, _get_busy, notify=busyChanged)
    progressDone = Property(int, _get_done, notify=progressChanged)
    progressTotal = Property(int, _get_total, notify=progressChanged)
    log = Property(str, _get_log, notify=logChanged)

    def append_log(self, line: str) -> None:
        self._log.append(line)
        self.logChanged.emit()

    # --- QML 동작 ---
    def add_files(self, paths: list[Path]) -> None:
        for path in paths:
            if path.suffix.lower() not in INPUT_SUFFIXES or not path.is_file():
                self.append_log(f"건너뜀 · {path.name}: 지원하지 않는 파일입니다")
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

    @Slot(list)
    def removePaths(self, paths: list[str]) -> None:
        """목록에서만 뺀다. 원본 파일은 건드리지 않는다."""
        removed = {Path(path) for path in paths}
        self._files = [path for path in self._files if path not in removed]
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
        self._output.set_custom_folder(_to_path(url))

    @Slot(result="QVariantMap")
    def findOutputFolders(self) -> dict[str, list[str]]:
        """저장 폴더 중 있는 것은 URL로, 아직 없는 것은 경로로 돌려준다."""
        sources = self._files or [Path()]  # 지정한 폴더는 파일이 없어도 열 수 있다
        folders = list(dict.fromkeys(self.output_settings.folder_for(source) for source in sources))
        return {
            "existing": [QUrl.fromLocalFile(str(folder)).toString() for folder in folders if folder.is_dir()],
            "missing": [str(folder) for folder in folders if not folder.is_dir()],
        }

    @Slot(str)
    def reportOpenFailure(self, name: str) -> None:
        self.append_log(f"열지 못했습니다 · {name}: 파일이 없거나 연결된 앱이 없습니다")

    @Slot()
    def start(self) -> None:
        if self._worker is not None or not self._files or not self._options.valid or self._output.problem:
            return
        self._out_dirs = []
        self._log.clear()
        self.logChanged.emit()
        self._on_progress(0, 0)
        worker = ConversionWorker(
            list(self._files), self._options.to_options(self.output_settings), self._options.merging
        )
        worker.progress.connect(self._on_progress)
        worker.message.connect(self.append_log)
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
