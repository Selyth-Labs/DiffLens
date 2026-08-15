import cv2
import numpy as np
from PySide6.QtCore import Qt
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtWidgets import QLabel, QSizePolicy

class ImageViewer(QLabel):
    def __init__(self, parent=None):
        super().__init__(parent)

        self._image = None

        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding
        )
        self.setMinimumSize(300, 200)
        self.setText("이미지를 불러오세요.")

    def set_image(self, image: np.ndarray | None):
        if image is None:
            self.clear()
            self.setText("이미지를 불러오세요.")
            self._image = None
            return

        self._image = image.copy()
        self._update_pixmap()

    def clear_image(self):
        self._image = None
        self.clear()
        self.setText("이미지를 불러오세요.")

    def resizeEvent(self, event):
        super().resizeEvent(event)

        if self._image is not None:
            self._update_pixmap()

    def _update_pixmap(self):
        if self._image is None:
            return

        image = self._image

        if image.ndim == 2:
            height, width = image.shape

            q_image = QImage(
                image.data,
                width,
                height,
                width,
                QImage.Format.Format_Grayscale8
            )
        else:
            rgb_image = cv2.cvtColor(
                image,
                cv2.COLOR_BGR2RGB
            )

            height, width, channels = rgb_image.shape
            bytes_per_line = channels * width

            q_image = QImage(
                rgb_image.data,
                width,
                height,
                bytes_per_line,
                QImage.Format.Format_RGB888
            )

        pixmap = QPixmap.fromImage(q_image)

        pixmap = pixmap.scaled(
            self.size(),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )

        self.setPixmap(pixmap)