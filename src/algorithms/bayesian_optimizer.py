"""贝叶斯优化（高斯过程简化版）."""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray

FloatArray = NDArray[np.float64]


def rbf_kernel(x1: FloatArray, x2: FloatArray, length_scale: float = 1.0) -> FloatArray:
    """RBF核."""
    x1 = np.atleast_2d(x1)
    x2 = np.atleast_2d(x2)
    sqdist = np.sum(x1**2, axis=1).reshape(-1, 1) + np.sum(x2**2, axis=1) - 2 * np.dot(x1, x2.T)
    return np.exp(-0.5 * sqdist / (length_scale ** 2))


class GaussianProcessOptimizer:
    """高斯过程优化器."""

    def __init__(self, acquisition: str = "expected_improvement", kernel: str = "rbf") -> None:
        self.acquisition = acquisition
        self.kernel = kernel
        self.X: list[dict[str, float]] = []
        self.y: list[float] = []

    def fit(self, X: list[dict[str, float]], y: list[float]) -> None:
        self.X = X
        self.y = y

    def update(self, x: dict[str, float], y: float) -> None:
        self.X.append(x)
        self.y.append(y)

    def suggest(self, param_space: dict[str, tuple[float, float]]) -> dict[str, float]:
        """随机建议（简化版）."""
        return {
            k: float(np.random.uniform(low, high))
            for k, (low, high) in param_space.items()
        }
