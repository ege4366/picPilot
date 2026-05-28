from __future__ import annotations

from pathlib import Path
import math

import cv2


def calculate_sharpness_score(image_path: Path) -> float:
    """Calculate a normalized sharpness score for an image.

    Uses OpenCV variance of the Laplacian as the raw sharpness metric.

    Normalization heuristic:
    - raw variance is mapped to [0.0, 1.0] by dividing by 1000.0 and clipping.
    - This is a simple heuristic: values >=1000 map to 1.0, smaller values scale
      linearly. Adjust the scale constant if you need different sensitivity.

    Returns a float between 0.0 and 1.0.
    """
    img = cv2.imread(str(image_path), cv2.IMREAD_GRAYSCALE)
    if img is None:
        return 0.0
    lap = cv2.Laplacian(img, cv2.CV_64F)
    var = float(lap.var())
    # simple normalization
    score = var / 1000.0
    if math.isnan(score) or score < 0.0:
        return 0.0
    return min(score, 1.0)
