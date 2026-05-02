"""相变检测（有限尺度标度）."""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray

FloatArray = NDArray[np.float64]


def finite_size_scaling_fit(window: FloatArray) -> tuple[bool, float, float, float]:
    """有限尺度标度拟合.

    Returns:
        (detected, nu, t_c, r_squared)
    """
    y = np.asarray(window, dtype=np.float64).flatten()
    x = np.arange(len(y), dtype=np.float64)
    if len(y) < 10:
        return False, -1.0, -1.0, 0.0
    # 简单幂律拟合：y ~ |x - t_c|^(-nu)
    # 取对数线性回归
    log_y = np.log(np.abs(y) + 1e-12)
    log_x = np.log(x + 1e-12)
    # 线性回归
    mean_x, mean_y = np.mean(log_x), np.mean(log_y)
    cov = np.mean((log_x - mean_x) * (log_y - mean_y))
    var_x = np.mean((log_x - mean_x) ** 2)
    if var_x < 1e-12:
        return False, -1.0, -1.0, 0.0
    slope = cov / var_x
    intercept = mean_y - slope * mean_x
    # 预测
    pred = intercept + slope * log_x
    ss_res = np.sum((log_y - pred) ** 2)
    ss_tot = np.sum((log_y - mean_y) ** 2)
    r_squared = 1.0 - ss_res / (ss_tot + 1e-12)
    # 判定
    nu = float(-slope) if slope < 0 else 0.0
    detected = r_squared > 0.8 and 0.1 < nu < 5.0
    return detected, nu, float(len(y) / 2), float(r_squared)
