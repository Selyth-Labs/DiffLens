from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QCheckBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSlider,
    QVBoxLayout,
    QWidget,
)

class ControlPanel(QWidget):
    open_image_a = Signal()
    open_image_b = Signal()
    compare_requested = Signal()
    highlight_toggled = Signal(bool)
    threshold_changed = Signal(int)

    DEFAULT_THRESHOLD = 30

    def __init__(self, parent=None):
        super().__init__(parent)

        self.open_a_button = QPushButton("이미지 A 열기")
        self.open_b_button = QPushButton("이미지 B 열기")
        self.compare_button = QPushButton("비교하기")

        self.highlight_toggle = QCheckBox("차이 강조하기")
        self.highlight_toggle.setChecked(True)

        self.threshold_slider = QSlider(
            Qt.Orientation.Horizontal
        )
        self.threshold_slider.setRange(0, 255)
        self.threshold_slider.setValue(
            self.DEFAULT_THRESHOLD
        )

        self.threshold_value_label = QLabel(
            str(self.DEFAULT_THRESHOLD)
        )

        self.threshold_default_button = QPushButton(
            "기본값"
        )

        threshold_layout = QHBoxLayout()

        threshold_label = QLabel("민감도")

        threshold_layout.addWidget(
            threshold_label
        )

        threshold_layout.addWidget(
            self.threshold_slider
        )

        threshold_layout.addWidget(
            self.threshold_value_label
        )

        threshold_layout.addWidget(
            self.threshold_default_button
        )

        button_layout = QHBoxLayout()

        button_layout.addWidget(
            self.open_a_button
        )

        button_layout.addWidget(
            self.open_b_button
        )

        button_layout.addWidget(
            self.compare_button
        )

        button_layout.addWidget(
            self.highlight_toggle
        )

        layout = QVBoxLayout(self)

        layout.addLayout(button_layout)
        layout.addLayout(threshold_layout)

        self.open_a_button.clicked.connect(
            self.open_image_a.emit
        )

        self.open_b_button.clicked.connect(
            self.open_image_b.emit
        )

        self.compare_button.clicked.connect(
            self.compare_requested.emit
        )

        self.highlight_toggle.toggled.connect(
            self.highlight_toggled.emit
        )

        self.threshold_slider.valueChanged.connect(
            self._on_threshold_changed
        )

        self.threshold_default_button.clicked.connect(
            self._reset_threshold
        )

    def _on_threshold_changed(self, value: int):
        self.threshold_value_label.setText(
            str(value)
        )

        self.threshold_changed.emit(value)

    def _reset_threshold(self):
        self.threshold_slider.setValue(
            self.DEFAULT_THRESHOLD
        )

    def set_compare_enabled(self, enabled: bool):
        self.compare_button.setEnabled(enabled)

    def set_highlight_enabled(self, enabled: bool):
        self.highlight_toggle.setEnabled(enabled)

    def set_threshold_enabled(self, enabled: bool):
        self.threshold_slider.setEnabled(enabled)
        self.threshold_default_button.setEnabled(enabled)

    def is_highlight_enabled(self) -> bool:
        return self.highlight_toggle.isChecked()

    def get_threshold(self) -> int:
        return self.threshold_slider.value()