from pathlib import Path
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QVBoxLayout,
    QWidget,
)
from core.comparator import ImageComparator
from core.processor import DifferenceProcessor
from ui.controls import ControlPanel
from ui.image_viewer import ImageViewer
from utils.image_utils import load_image

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Image Difference Viewer")
        self.resize(1200, 800)

        self.image_a = None
        self.image_b = None
        self.comparison_result = None

        self.comparator = ImageComparator()
        self.processor = DifferenceProcessor()

        self._setup_ui()
        self._connect_signals()

    def _setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout(central_widget)

        image_layout = QHBoxLayout()

        image_a_container = QVBoxLayout()
        image_b_container = QVBoxLayout()

        self.image_a_label = QLabel("이미지 A")
        self.image_b_label = QLabel("이미지 B")

        self.image_a_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.image_b_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.viewer_a = ImageViewer()
        self.viewer_b = ImageViewer()

        image_a_container.addWidget(
            self.image_a_label
        )

        image_a_container.addWidget(
            self.viewer_a
        )

        image_b_container.addWidget(
            self.image_b_label
        )

        image_b_container.addWidget(
            self.viewer_b
        )

        image_layout.addLayout(
            image_a_container
        )

        image_layout.addLayout(
            image_b_container
        )

        self.result_label = QLabel(
            "비교 화면"
        )

        self.result_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.result_viewer = ImageViewer()

        self.controls = ControlPanel()

        main_layout.addLayout(
            image_layout,
            3
        )

        main_layout.addWidget(
            self.result_label
        )

        main_layout.addWidget(
            self.result_viewer,
            3
        )

        main_layout.addWidget(
            self.controls
        )

    def _connect_signals(self):
        self.controls.open_image_a.connect(
            self._open_image_a
        )

        self.controls.open_image_b.connect(
            self._open_image_b
        )

        self.controls.compare_requested.connect(
            self._compare_images
        )

        self.controls.highlight_toggled.connect(
            self._toggle_highlight
        )

        self.controls.threshold_changed.connect(
            self._threshold_changed
        )

    def _open_image_a(self):
        path = self._select_image()

        if not path:
            return

        try:
            self.image_a = load_image(path)
            self.viewer_a.set_image(
                self.image_a
            )

            self._update_compare_state()

        except ValueError as error:
            self._show_error(str(error))

    def _open_image_b(self):
        path = self._select_image()

        if not path:
            return

        try:
            self.image_b = load_image(path)
            self.viewer_b.set_image(
                self.image_b
            )

            self._update_compare_state()

        except ValueError as error:
            self._show_error(str(error))

    def _select_image(self) -> str:
        path, _ = QFileDialog.getOpenFileName(
            self,
            "이미지 선택",
            str(Path.home()),
            "Images (*.png *.jpg *.jpeg *.bmp *.webp *.tiff)"
        )

        return path

    def _update_compare_state(self):
        enabled = (
            self.image_a is not None
            and self.image_b is not None
        )

        self.controls.set_compare_enabled(
            enabled
        )

    def _compare_images(self):
        if self.image_a is None or self.image_b is None:
            return

        try:
            self.comparison_result = (
                self.comparator.compare(
                    self.image_a,
                    self.image_b
                )
            )

            self.comparison_result = (
                self.processor.process(
                    self.image_a,
                    self.comparison_result
                )
            )

            self._toggle_highlight(
                self.controls.is_highlight_enabled()
            )

        except ValueError as error:
            self._show_error(str(error))

    def _threshold_changed(self, value: int):
        if self.comparison_result is None:
            return

        try:
            self.comparison_result = (
                self.comparator.set_threshold(
                    value
                )
            )

            self.comparison_result = (
                self.processor.process(
                    self.image_a,
                    self.comparison_result
                )
            )

            self._toggle_highlight(
                self.controls.is_highlight_enabled()
            )

        except ValueError as error:
            self._show_error(str(error))

    def _toggle_highlight(self, enabled: bool):
        if self.comparison_result is None:
            return

        if enabled:
            self.result_viewer.set_image(
                self.comparison_result.highlighted_image
            )
        else:
            self.result_viewer.set_image(
                self.image_a
            )

    def _show_error(self, message: str):
        QMessageBox.critical(
            self,
            "오류",
            message
        )