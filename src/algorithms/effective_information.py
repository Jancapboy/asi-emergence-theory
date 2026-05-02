"""有效信息（EI）计算."""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray

from src.utils.math_utils import kl_divergence_vectorized

FloatArray = NDArray[np.float64]


def compute_ei_pair(transition_matrix: FloatArray) -> tuple[float, float]:
    """计算EI（简化版）."""
    n = transition_matrix.shape[0]
    uniform_mean = transition_matrix.mean(axis=0)
    ei = float(np.mean(kl_divergence_vectorized(transition_matrix, uniform_mean)))
    return ei, ei
