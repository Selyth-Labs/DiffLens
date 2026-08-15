import cv2
import numpy as np


class ImageAligner:
    def __init__(
        self,
        max_features: int = 5000,
        ratio_threshold: float = 0.75,
        min_matches: int = 12,
        min_inlier_ratio: float = 0.5,
        max_reprojection_error: float = 3.0,
        min_spatial_coverage: float = 0.15,
        max_scale_change: float = 0.2,
        max_rotation: float = 15.0
    ):
        self.max_features = max_features
        self.ratio_threshold = ratio_threshold
        self.min_matches = min_matches
        self.min_inlier_ratio = min_inlier_ratio
        self.max_reprojection_error = max_reprojection_error
        self.min_spatial_coverage = min_spatial_coverage
        self.max_scale_change = max_scale_change
        self.max_rotation = max_rotation

        self.orb = cv2.ORB_create(
            nfeatures=max_features
        )

        self.matcher = cv2.BFMatcher(
            cv2.NORM_HAMMING
        )

    def align(
        self,
        reference: np.ndarray,
        target: np.ndarray
    ) -> tuple[np.ndarray, float, bool]:

        gray_reference = cv2.cvtColor(
            reference,
            cv2.COLOR_BGR2GRAY
        )

        gray_target = cv2.cvtColor(
            target,
            cv2.COLOR_BGR2GRAY
        )

        keypoints_reference, descriptors_reference = (
            self.orb.detectAndCompute(
                gray_reference,
                None
            )
        )

        keypoints_target, descriptors_target = (
            self.orb.detectAndCompute(
                gray_target,
                None
            )
        )

        if descriptors_reference is None or descriptors_target is None:
            return target, 0.0, False

        matches = self.matcher.knnMatch(
            descriptors_target,
            descriptors_reference,
            k=2
        )

        good_matches = []

        for pair in matches:
            if len(pair) != 2:
                continue

            first, second = pair

            if first.distance < self.ratio_threshold * second.distance:
                good_matches.append(first)

        total_matches = len(good_matches)

        if total_matches < self.min_matches:
            return target, 0.0, False

        target_points = np.float32([
            keypoints_target[m.queryIdx].pt
            for m in good_matches
        ]).reshape(-1, 1, 2)

        reference_points = np.float32([
            keypoints_reference[m.trainIdx].pt
            for m in good_matches
        ]).reshape(-1, 1, 2)

        matrix, inlier_mask = cv2.estimateAffinePartial2D(
            target_points,
            reference_points,
            method=cv2.RANSAC,
            ransacReprojThreshold=self.max_reprojection_error
        )

        if matrix is None or inlier_mask is None:
            return target, 0.0, False

        inlier_mask = inlier_mask.ravel().astype(bool)

        inlier_count = int(np.count_nonzero(inlier_mask))
        inlier_ratio = inlier_count / total_matches

        if inlier_ratio < self.min_inlier_ratio:
            return target, inlier_ratio, False

        reprojection_error = self._calculate_reprojection_error(
            target_points[inlier_mask],
            reference_points[inlier_mask],
            matrix
        )

        if reprojection_error > self.max_reprojection_error:
            return target, inlier_ratio, False

        spatial_coverage = self._calculate_spatial_coverage(
            reference_points[inlier_mask],
            reference.shape
        )

        if spatial_coverage < self.min_spatial_coverage:
            return target, inlier_ratio, False

        if not self._validate_transform(matrix):
            return target, inlier_ratio, False

        height, width = reference.shape[:2]

        aligned = cv2.warpAffine(
            target,
            matrix,
            (width, height),
            flags=cv2.INTER_LINEAR,
            borderMode=cv2.BORDER_CONSTANT
        )

        confidence = self._calculate_confidence(
            inlier_ratio,
            reprojection_error,
            spatial_coverage
        )

        return aligned, confidence, True

    def _calculate_reprojection_error(
        self,
        target_points: np.ndarray,
        reference_points: np.ndarray,
        matrix: np.ndarray
    ) -> float:

        projected_points = cv2.transform(
            target_points,
            matrix
        )

        errors = np.linalg.norm(
            projected_points - reference_points,
            axis=2
        )

        return float(
            np.sqrt(np.mean(errors ** 2))
        )

    def _calculate_spatial_coverage(
        self,
        points: np.ndarray,
        image_shape: tuple
    ) -> float:

        if len(points) < 3:
            return 0.0

        height, width = image_shape[:2]

        points = points.reshape(-1, 2)

        min_x = np.min(points[:, 0])
        max_x = np.max(points[:, 0])
        min_y = np.min(points[:, 1])
        max_y = np.max(points[:, 1])

        covered_width = max_x - min_x
        covered_height = max_y - min_y

        if width <= 0 or height <= 0:
            return 0.0

        width_ratio = covered_width / width
        height_ratio = covered_height / height

        coverage = width_ratio * height_ratio

        return float(
            np.clip(coverage, 0.0, 1.0)
        )

    def _validate_transform(
        self,
        matrix: np.ndarray
    ) -> bool:

        a = matrix[0, 0]
        b = matrix[0, 1]
        c = matrix[1, 0]
        d = matrix[1, 1]

        scale_x = np.sqrt(
            a * a + c * c
        )

        scale_y = np.sqrt(
            b * b + d * d
        )

        average_scale = (
            scale_x + scale_y
        ) / 2.0

        if abs(average_scale - 1.0) > self.max_scale_change:
            return False

        rotation = np.degrees(
            np.arctan2(c, a)
        )

        if abs(rotation) > self.max_rotation:
            return False

        return True

    def _calculate_confidence(
        self,
        inlier_ratio: float,
        reprojection_error: float,
        spatial_coverage: float
    ) -> float:

        inlier_score = np.clip(
            inlier_ratio,
            0.0,
            1.0
        )

        reprojection_score = np.clip(
            1.0 - (
                reprojection_error /
                self.max_reprojection_error
            ),
            0.0,
            1.0
        )

        spatial_score = np.clip(
            spatial_coverage,
            0.0,
            1.0
        )

        confidence = (
            inlier_score * 0.5
            + reprojection_score * 0.3
            + spatial_score * 0.2
        )

        return float(
            np.clip(confidence, 0.0, 1.0)
        )