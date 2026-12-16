"""변환을 백그라운드 스레드에서 실행하는 작업자."""

from pathlib import Path

from PySide6.QtCore import QThread, Signal

from image_converter.model import converter
from image_converter.model.converter import Cancelled, Options, Result


class ConversionWorker(QThread):
    progress = Signal(int, int)  # (완료 단위, 전체 단위). 단위는 파일 또는 PDF 페이지
    message = Signal(str)
    folderReady = Signal(Path)  # 결과가 들어 있는 폴더

    def __init__(self, files: list[Path], options: Options, merge: bool) -> None:
        super().__init__()
        self._files = files
        self._options = options
        self._merge = merge
        self._done = 0
        self._total = 0

    def run(self) -> None:
        try:
            if self._merge:
                self._run_merge()
            else:
                self._run_each()
        except Cancelled:
            self.message.emit("사용자가 변환을 취소했습니다")

    def _run_merge(self) -> None:
        self._set_total(len(self._files))
        try:
            result = converter.merge_to_pdf(self._files, self._options, self._on_step)
        except Cancelled:
            raise
        except Exception as e:
            self.message.emit(f"합치기 실패 · {e}")
        else:
            self._report("합치기", result)

    def _run_each(self) -> None:
        steps: dict[Path, int] = {}
        for path in self._files:
            try:
                steps[path] = converter.step_count(path, self._options.format)
            except Exception as e:
                self.message.emit(f"실패 · {path.name}: {e}")
        self._set_total(sum(steps.values()))

        finished = 0
        digits = len(str(len(self._files)))
        numbers = {path: f"{i:0{digits}d}" for i, path in enumerate(self._files, start=1)}
        for path, count in steps.items():
            self._check_cancelled()
            try:
                result = converter.convert(path, self._options, self._on_step, numbers[path])
            except Cancelled:
                raise
            except Exception as e:
                self.message.emit(f"실패 · {path.name}: {e}")
            else:
                self._report(path.name, result)
            finished += count
            self._done = finished  # 실패한 파일의 남은 단위도 지나간 것으로 센다
            self.progress.emit(self._done, self._total)

    def _set_total(self, total: int) -> None:
        self._total = total
        self.progress.emit(0, total)

    def _report(self, name: str, result: Result) -> None:
        note = f" ({result.note})" if result.note else ""
        self.message.emit(f"완료 · {name}{note} → {result.path}")
        self.folderReady.emit(result.folder)

    def _check_cancelled(self) -> None:
        if self.isInterruptionRequested():
            raise Cancelled

    def _on_step(self) -> None:
        self._done += 1
        self.progress.emit(self._done, self._total)
        if self._done < self._total:
            self._check_cancelled()
