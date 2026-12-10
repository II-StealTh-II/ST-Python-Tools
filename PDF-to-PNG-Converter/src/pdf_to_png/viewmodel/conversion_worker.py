"""변환을 백그라운드 스레드에서 실행하는 작업자."""

from pathlib import Path

from PySide6.QtCore import QThread, Signal

from pdf_to_png.model import converter


class ConversionWorker(QThread):
    progress = Signal(int, int)  # (완료 페이지, 전체 페이지)
    message = Signal(str)
    fileDone = Signal(Path)  # 출력 폴더

    def __init__(self, files: list[Path], dpi: int, output_root: Path | None) -> None:
        super().__init__()
        self._files = files
        self._dpi = dpi
        self._output_root = output_root
        self._done_pages = 0
        self._total_pages = 0

    def run(self) -> None:
        counts: dict[Path, int] = {}
        for path in self._files:
            try:
                counts[path] = converter.page_count(path)
            except Exception as e:
                self.message.emit(f"실패 · {path.name}: {e}")
        self._total_pages = sum(counts.values())
        self.progress.emit(0, self._total_pages)

        for path, pages in counts.items():
            if self.isInterruptionRequested():
                self.message.emit("사용자가 변환을 취소했습니다")
                return
            try:
                out_dir = converter.convert(path, self._dpi, self._output_root, self._on_page)
            except Exception as e:
                self.message.emit(f"실패 · {path.name}: {e}")
                continue
            self.message.emit(f"완료 · {path.name}: {pages}페이지 → {out_dir}")
            self.fileDone.emit(out_dir)

    def _on_page(self) -> bool:
        self._done_pages += 1
        self.progress.emit(self._done_pages, self._total_pages)
        return not self.isInterruptionRequested()
