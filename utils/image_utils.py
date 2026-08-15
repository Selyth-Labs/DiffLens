import cv2
import numpy as np

def load_image(path: str) -> np.ndarray:
    image = cv2.imread(path, cv2.IMREAD_UNCHANGED)

    if image is None:
        raise ValueError(
            f"이미지를 불러올 수 없습니다: {path}"
        )

    return normalize_channels(image)

def normalize_channels(image: np.ndarray) -> np.ndarray:
    if image.ndim == 2:
        return cv2.cvtColor(
            image,
            cv2.COLOR_GRAY2BGR
        )

    channels = image.shape[2]

    if channels == 1:
        return cv2.cvtColor(
            image,
            cv2.COLOR_GRAY2BGR
        )

    if channels == 3:
        return image

    if channels == 4:
        return cv2.cvtColor(
            image,
            cv2.COLOR_BGRA2BGR
        )

    raise ValueError(
        f"지원하지 않는 이미지 채널 수입니다: {channels}"
    )

def prepare_images(
    image_a: np.ndarray,
    image_b: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:

    if image_a is None or image_b is None:
        raise ValueError("비교할 이미지가 없습니다.")

    image_a = normalize_channels(image_a)
    image_b = normalize_channels(image_b)

    return image_a, image_b