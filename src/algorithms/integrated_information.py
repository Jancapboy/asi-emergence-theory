"""整合信息 Phi 近似."""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray

from src.algorithms.mutual_information import compute_mutual_information_discrete

FloatArray = NDArray[np.float64]


def approximate_phi_min_cut(
    system_state: FloatArray,
    strategy: str = "min_cut",
) -> float:
    """基于最小割的Phi近似."""
    if system_state.size < 2:
        return 0.0
    # 简化版：对半分割（先flatten避免多维数组按行切片）
    flat = system_state.flatten()
    mid = flat.size // 2
    a = flat[:mid]
    b = flat[mid:] if mid < flat.size else np.array([0.0])
    if a.size == 0 or b.size == 0:
        return 0.0
    mi = compute_mutual_information_discrete(a, b)
    return float(mi)
