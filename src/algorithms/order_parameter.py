"""序参量提取."""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray

FloatArray = NDArray[np.float64]


def extract_order_parameters(data: FloatArray) -> dict[str, float]:
    """提取序参量."""
    data = np.asarray(data, dtype=np.float64).flatten()
    return {
        "mean": float(np.mean(data)),
        "std": float(np.std(data)),
        "skewness": float(np.mean((data - np.mean(data))**3) / (np.std(data)**3 + 1e-12)),
    }
