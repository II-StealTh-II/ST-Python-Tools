"""변환을 백그라운드 스레드에서 실행하는 작업자."""

from pathlib import Path

from PySide6.QtCore import QThread, Signal

from png_to_ico.model import converter


class ConversionWorker(QThread):
    progress = Signal(int, int)  # (완료 파일, 전체 파일)
    message = Signal(str)
    fileDone = Signal(Path)  # 만들어진 ICO 경로

    def __init__(self, files: list[Path], output_root: Path | None, sizes: list[int]) -> None:
        super().__init__()
        self._files = files
        self._output_root = output_root
        self._sizes = sizes

    def run(self) -> None:
        total = len(self._files)
        self.progress.emit(0, total)
        for done, path in enumerate(self._files, start=1):
            if self.isInterruptionRequested():
                self.message.emit("사용자가 변환을 취소했습니다")
                return
            try:
                target = converter.convert(path, self._output_root, self._sizes)
            except Exception as e:
                self.message.emit(f"실패 · {path.name}: {e}")
            else:
                self.message.emit(f"완료 · {path.name} → {target}")
                self.fileDone.emit(target)
            self.progress.emit(done, total)
