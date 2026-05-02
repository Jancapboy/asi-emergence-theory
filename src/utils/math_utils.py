"""数学辅助函数."""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray

FloatArray = NDArray[np.float64]


def kl_divergence_vectorized(p: FloatArray, q: FloatArray) -> FloatArray:
    """KL散度（向量化）."""
    p = np.asarray(p, dtype=np.float64)
    q = np.asarray(q, dtype=np.float64)
    # 避免除零
    p = np.clip(p, 1e-12, 1.0)
    q = np.clip(q, 1e-12, 1.0)
    return np.sum(p * np.log(p / q), axis=1) if p.ndim > 1 else p * np.log(p / q)


def entropy_vectorized(p: FloatArray) -> FloatArray:
    """熵（向量化）."""
    p = np.asarray(p, dtype=np.float64)
    p = np.clip(p, 1e-12, 1.0)
    return -np.sum(p * np.log2(p), axis=1) if p.ndim > 1 else -p * np.log2(p)
