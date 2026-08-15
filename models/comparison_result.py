from dataclasses import dataclass
from typing import Optional
import numpy as np

@dataclass
class ComparisonResult:
    difference_mask: np.ndarray
    highlighted_image: Optional[np.ndarray] = None
    contours: Optional[list] = None
    difference_count: int = 0
    difference_ratio: float = 0.0
    alignment_applied: bool = False
    alignment_confidence: float = 0.0