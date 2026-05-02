"""互信息计算."""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray

FloatArray = NDArray[np.float64]


def compute_mutual_information_discrete(a: FloatArray, b: FloatArray) -> float:
    """离散互信息（简化直方图估计）."""
    a = np.asarray(a, dtype=np.float64).flatten()
    b = np.asarray(b, dtype=np.float64).flatten()
    # 等宽分箱
    n_bins = min(16, max(4, int(np.sqrt(max(len(a), len(b))))))
    a_bins = np.digitize(a, np.linspace(a.min(), a.max(), n_bins)) if a.max() > a.min() else np.zeros_like(a, dtype=int)
    b_bins = np.digitize(b, np.linspace(b.min(), b.max(), n_bins)) if b.max() > b.min() else np.zeros_like(b, dtype=int)
    # 联合直方图
    joint = np.zeros((n_bins + 1, n_bins + 1), dtype=np.float64)
    for i, j in zip(a_bins, b_bins):
        joint[int(i), int(j)] += 1.0
    joint /= joint.sum()
    p_a = joint.sum(axis=1)
    p_b = joint.sum(axis=0)
    mi = 0.0
    for i in range(joint.shape[0]):
        for j in range(joint.shape[1]):
            if joint[i, j] > 1e-12 and p_a[i] > 1e-12 and p_b[j] > 1e-12:
                mi += joint[i, j] * np.log(joint[i, j] / (p_a[i] * p_b[j]))
    return float(mi)
