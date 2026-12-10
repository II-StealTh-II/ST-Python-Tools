"""메인 화면의 상태(파일 목록, 저장 위치, 진행 상황)를 관리한다."""

from pathlib import Path

from PySide6.QtCore import QObject, Signal

from png_to_ico.model import converter
from png_to_ico.viewmodel.conversion_worker import ConversionWorker


class MainViewModel(QObject):
    filesChanged = Signal(list)  # list[Path]
    outputRootChanged = Signal(object)  # Path | None
    busyChanged = Signal(bool)
    progressChanged = Signal(int, int)
    logMessage = Signal(str)
    conversionFinished = Signal(list)  # 결과가 담긴 폴더 list[Path]

    def __init__(self) -> None:
        super().__init__()
        self._files: list[Path] = []
        self._output_root: Path | None = None
        self._worker: ConversionWorker | None = None
        self._out_dirs: list[Path] = []

    @property
    def files(self) -> list[Path]:
        return list(self._files)

    @property
    def output_root(self) -> Path | None:
        return self._output_root

    @property
    def busy(self) -> bool:
        return self._worker is not None

    def add_files(self, paths: list[Path]) -> None:
        for path in paths:
            if path.suffix.lower() not in converter.INPUT_SUFFIXES or not path.is_file():
                self.logMessage.emit(f"건너뜀 · {path.name}: PNG 파일이 아닙니다")
            elif path not in self._files:
                self._files.append(path)
        self.filesChanged.emit(self.files)

    def remove_files(self, indexes: list[int]) -> None:
        for i in sorted(indexes, reverse=True):
            del self._files[i]
        self.filesChanged.emit(self.files)

    def clear_files(self) -> None:
        self._files.clear()
        self.filesChanged.emit(self.files)

    def set_output_root(self, path: Path | None) -> None:
        self._output_root = path
        self.outputRootChanged.emit(path)

    def start(self) -> None:
        if self.busy or not self._files:
            return
        self._out_dirs = []
        worker = ConversionWorker(self.files, self._output_root)
        worker.progress.connect(self.progressChanged)
        worker.message.connect(self.logMessage)
        worker.fileDone.connect(lambda target: self._out_dirs.append(target.parent))
        worker.finished.connect(self._on_finished)
        self._worker = worker
        self.busyChanged.emit(True)
        worker.start()

    def cancel(self) -> None:
        if self._worker is not None:
            self._worker.requestInterruption()

    def shutdown(self) -> None:
        """창을 닫을 때 진행 중인 작업을 멈추고 끝날 때까지 기다린다."""
        if self._worker is not None:
            self._worker.requestInterruption()
            self._worker.wait()

    def _on_finished(self) -> None:
        if self._worker is not None:
            self._worker.deleteLater()
        self._worker = None
        self.busyChanged.emit(False)
        self.conversionFinished.emit(list(dict.fromkeys(self._out_dirs)))
