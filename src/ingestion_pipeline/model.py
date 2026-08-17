from __future__ import annotations

import numpy as np


class ArtifactModel:
    """Serializable model payload that matches EIM's `predict()` expectations."""

    def __init__(self, feature_count: int):
        self.feature_count = feature_count

    def predict(self, rows):
        matrix = np.asarray(rows, dtype=float)
        if matrix.size == 0:
            return np.asarray([], dtype=float)
        return np.clip(np.mean(np.abs(matrix), axis=1) / 2.0, 0.0, 1.0)

