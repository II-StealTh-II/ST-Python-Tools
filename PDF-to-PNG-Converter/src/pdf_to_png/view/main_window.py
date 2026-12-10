"""메인 창: 파일 목록(드래그 앤 드롭), 변환 설정, 진행 상황 표시."""

from pathlib import Path

from PySide6.QtCore import QUrl
from PySide6.QtGui import QCloseEvent, QDesktopServices, QDragEnterEvent, QDropEvent
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFileDialog,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPlainTextEdit,
    QProgressBar,
    QPushButton,
    QStyle,
    QVBoxLayout,
    QWidget,
)

from pdf_to_png import APP_NAME, APP_VERSION
from pdf_to_png.model import converter
from pdf_to_png.view.drop_list import DropList
from pdf_to_png.viewmodel.main_viewmodel import MainViewModel

MAX_FOLDERS_TO_OPEN = 5  # 탐색기 창이 한꺼번에 너무 많이 열리지 않도록 제한


class MainWindow(QMainWindow):
    def __init__(self, vm: MainViewModel) -> None:
        super().__init__()
        self._vm = vm
        self.setWindowTitle(f"{APP_NAME} v{APP_VERSION}")
        self.setFixedSize(640, 620)
        self.setAcceptDrops(True)

        self._files_box = QGroupBox()
        self._file_list = DropList("PDF 파일을 여기에 끌어다 놓으세요\n또는 [파일 추가…]를 누르세요")
        self._add_button = self._button("파일 추가…", QStyle.StandardPixmap.SP_DialogOpenButton)
        self._remove_button = self._button("선택 삭제", QStyle.StandardPixmap.SP_TrashIcon)
        self._clear_button = self._button("모두 지우기", QStyle.StandardPixmap.SP_DialogResetButton)

        self._dpi_combo = QComboBox()
        for dpi in converter.DPI_CHOICES:
            self._dpi_combo.addItem(f"{dpi} DPI", dpi)
        self._dpi_combo.setCurrentIndex(converter.DPI_CHOICES.index(vm.dpi))

        self._output_label = QLabel()
        self._output_label.setWordWrap(True)
        self._output_browse = self._button("폴더 지정…", QStyle.StandardPixmap.SP_DirOpenIcon)
        self._output_reset = QPushButton("PDF와 같은 폴더")
        self._open_after = QCheckBox("변환이 끝나면 결과 폴더 열기")
        self._open_after.setChecked(True)

        self._start_button = self._button("변환 시작", QStyle.StandardPixmap.SP_MediaPlay)
        self._start_button.setDefault(True)
        self._start_button.setMinimumHeight(36)
        self._start_button.setStyleSheet("font-weight: bold; padding: 0 18px;")
        self._cancel_button = self._button("취소", QStyle.StandardPixmap.SP_DialogCancelButton)
        self._cancel_button.setMinimumHeight(36)
        self._progress = QProgressBar()
        self._progress.setFormat("%v / %m 페이지")
        self._progress.setMinimumHeight(24)
        self._log = QPlainTextEdit()
        self._log.setReadOnly(True)
        self._log.setPlaceholderText("변환 결과가 여기에 표시됩니다")

        self._build_layout()
        self._bind()
        self._on_output_root_changed(None)
        self._on_files_changed(vm.files)

    def _button(self, text: str, icon: QStyle.StandardPixmap) -> QPushButton:
        return QPushButton(self.style().standardIcon(icon), text)

    def _build_layout(self) -> None:
        list_buttons = QHBoxLayout()
        for button in (self._add_button, self._remove_button, self._clear_button):
            list_buttons.addWidget(button)
        list_buttons.addStretch()
        files_layout = QVBoxLayout(self._files_box)
        files_layout.addWidget(self._file_list)
        files_layout.addLayout(list_buttons)

        output_row = QHBoxLayout()
        output_row.addWidget(self._output_label, 1)
        output_row.addWidget(self._output_browse)
        output_row.addWidget(self._output_reset)

        settings_box = QGroupBox("설정")
        settings = QFormLayout(settings_box)
        settings.addRow("해상도", self._dpi_combo)
        settings.addRow("저장 위치", output_row)
        settings.addRow("", self._open_after)

        run_row = QHBoxLayout()
        run_row.addWidget(self._progress, 1)
        run_row.addWidget(self._start_button)
        run_row.addWidget(self._cancel_button)

        log_box = QGroupBox("결과")
        QVBoxLayout(log_box).addWidget(self._log)

        root = QVBoxLayout()
        root.setContentsMargins(12, 12, 12, 12)
        root.setSpacing(10)
        root.addWidget(self._files_box, 3)
        root.addWidget(settings_box)
        root.addLayout(run_row)
        root.addWidget(log_box, 2)

        central = QWidget()
        central.setLayout(root)
        self.setCentralWidget(central)

    def _bind(self) -> None:
        vm = self._vm
        self._add_button.clicked.connect(self._pick_files)
        self._remove_button.clicked.connect(
            lambda: vm.remove_files([i.row() for i in self._file_list.selectedIndexes()])
        )
        self._clear_button.clicked.connect(vm.clear_files)
        self._dpi_combo.currentIndexChanged.connect(
            lambda _: setattr(vm, "dpi", self._dpi_combo.currentData())
        )
        self._output_browse.clicked.connect(self._pick_output_root)
        self._output_reset.clicked.connect(lambda: vm.set_output_root(None))
        self._start_button.clicked.connect(self._start)
        self._cancel_button.clicked.connect(vm.cancel)

        vm.filesChanged.connect(self._on_files_changed)
        vm.outputRootChanged.connect(self._on_output_root_changed)
        vm.busyChanged.connect(self._on_busy_changed)
        vm.progressChanged.connect(self._on_progress)
        vm.logMessage.connect(self._log.appendPlainText)
        vm.conversionFinished.connect(self._on_finished)

    # --- 사용자 입력 ---
    def _pick_files(self) -> None:
        picked, _ = QFileDialog.getOpenFileNames(
            self, "변환할 PDF 파일 선택", "", "PDF 파일 (*.pdf)"
        )
        self._vm.add_files([Path(p) for p in picked])

    def _pick_output_root(self) -> None:
        picked = QFileDialog.getExistingDirectory(self, "저장할 폴더 선택")
        if picked:
            self._vm.set_output_root(Path(picked))

    def _start(self) -> None:
        self._log.clear()
        self._progress.setValue(0)
        self._vm.start()

    def dragEnterEvent(self, event: QDragEnterEvent) -> None:
        if not self._vm.busy and event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event: QDropEvent) -> None:
        self._vm.add_files(
            [Path(url.toLocalFile()) for url in event.mimeData().urls() if url.isLocalFile()]
        )
        event.acceptProposedAction()

    def closeEvent(self, event: QCloseEvent) -> None:
        self._vm.shutdown()
        event.accept()

    # --- 상태 반영 ---
    def _on_files_changed(self, files: list[Path]) -> None:
        self._file_list.set_paths(files)
        self._files_box.setTitle(f"변환할 PDF ({len(files)}개)")
        self._on_busy_changed(self._vm.busy)

    def _on_output_root_changed(self, path: Path | None) -> None:
        self._output_label.setText(str(path) if path else "PDF와 같은 폴더 (<파일명>_png)")
        self._output_reset.setEnabled(path is not None and not self._vm.busy)

    def _on_busy_changed(self, busy: bool) -> None:
        has_files = bool(self._vm.files)
        for widget in (
            self._file_list, self._add_button, self._dpi_combo,
            self._output_browse, self._open_after,
        ):
            widget.setEnabled(not busy)
        self._remove_button.setEnabled(not busy and has_files)
        self._clear_button.setEnabled(not busy and has_files)
        self._output_reset.setEnabled(not busy and self._vm.output_root is not None)
        self._start_button.setEnabled(not busy and has_files)
        self._cancel_button.setEnabled(busy)

    def _on_progress(self, done: int, total: int) -> None:
        self._progress.setMaximum(max(total, 1))
        self._progress.setValue(done)

    def _on_finished(self, out_dirs: list[Path]) -> None:
        if not self._open_after.isChecked():
            return
        for out_dir in out_dirs[:MAX_FOLDERS_TO_OPEN]:
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(out_dir)))
