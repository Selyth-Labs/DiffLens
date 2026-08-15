import cv2
import numpy as np
from core.alignment import ImageAligner
from models.comparison_result import ComparisonResult
from utils.image_utils import prepare_images

class ImageComparator:
    DEFAULT_THRESHOLD = 30

    def __init__(
        self,
        threshold: int = DEFAULT_THRESHOLD
    ):
        self.threshold = threshold
        self.aligner = ImageAligner()

        self._gray_diff = None
        self._alignment_confidence = 0.0
        self._alignment_applied = False

    def compare(
        self,
        image_a: np.ndarray,
        image_b: np.ndarray
    ) -> ComparisonResult:

        image_a, image_b = prepare_images(
            image_a,
            image_b
        )

        aligned_image_b, confidence, aligned = (
            self.aligner.align(
                image_a,
                image_b
            )
        )

        diff = cv2.absdiff(
            image_a,
            aligned_image_b
        )

        self._gray_diff = cv2.cvtColor(
            diff,
            cv2.COLOR_BGR2GRAY
        )

        self._alignment_confidence = confidence
        self._alignment_applied = aligned

        return self._build_result()

    def set_threshold(
        self,
        threshold: int
    ) -> ComparisonResult | None:

        self.threshold = int(
            np.clip(threshold, 0, 255)
        )

        if self._gray_diff is None:
            return None

        return self._build_result()

    def _build_result(self) -> ComparisonResult:
        _, mask = cv2.threshold(
            self._gray_diff,
            self.threshold,
            255,
            cv2.THRESH_BINARY
        )

        kernel = np.ones(
            (3, 3),
            np.uint8
        )

        mask = cv2.morphologyEx(
            mask,
            cv2.MORPH_OPEN,
            kernel
        )

        mask = cv2.morphologyEx(
            mask,
            cv2.MORPH_CLOSE,
            kernel
        )

        contours, _ = cv2.findContours(
            mask,
            cv2.RETR_EXTERNAL,
            cv2.CHAIN_APPROX_SIMPLE
        )

        difference_count = cv2.countNonZero(mask)

        total_pixels = (
            mask.shape[0] *
            mask.shape[1]
        )

        difference_ratio = (
            difference_count / total_pixels
            if total_pixels > 0
            else 0.0
        )

        return ComparisonResult(
            difference_mask=mask,
            contours=contours,
            difference_count=difference_count,
            difference_ratio=difference_ratio,
            alignment_applied=self._alignment_applied,
            alignment_confidence=self._alignment_confidence
        )