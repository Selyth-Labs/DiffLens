import cv2
import numpy as np
from models.comparison_result import ComparisonResult

class DifferenceProcessor:
    def __init__(
        self,
        highlight_color: tuple[int, int, int] = (255, 0, 255),
        alpha: float = 0.65
    ):
        self.highlight_color = highlight_color
        self.alpha = alpha

    def process(
        self,
        image: np.ndarray,
        result: ComparisonResult
    ) -> ComparisonResult:
        highlighted = self._create_overlay(
            image,
            result.difference_mask
        )

        highlighted = self._draw_contours(
            highlighted,
            result.contours
        )

        result.highlighted_image = highlighted

        return result

    def _create_overlay(
        self,
        image: np.ndarray,
        mask: np.ndarray
    ) -> np.ndarray:
        overlay = np.zeros_like(image)
        overlay[:] = self.highlight_color

        mask_bool = mask > 0

        result = image.copy()

        result[mask_bool] = cv2.addWeighted(
            image[mask_bool],
            1.0 - self.alpha,
            overlay[mask_bool],
            self.alpha,
            0
        )

        return result

    def _draw_contours(
        self,
        image: np.ndarray,
        contours: list
    ) -> np.ndarray:
        result = image.copy()

        if contours:
            cv2.drawContours(
                result,
                contours,
                -1,
                self.highlight_color,
                2
            )

        return result