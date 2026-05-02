"""遗传算法引擎（简化版）."""

from __future__ import annotations

import copy
import numpy as np
from numpy.typing import NDArray

FloatArray = NDArray[np.float64]


def tournament_selection(
    population: list,
    fitnesses: list[float],
    k: int = 3,
) -> list:
    """锦标赛选择."""
    selected = []
    for _ in range(len(population)):
        idx = np.random.choice(len(population), k, replace=False)
        best = idx[np.argmax([fitnesses[i] for i in idx])]
        selected.append(copy.deepcopy(population[best]))
    return selected


def crossover(a: FloatArray, b: FloatArray, rate: float = 0.8) -> tuple[FloatArray, FloatArray]:
    """单点交叉."""
    if np.random.rand() > rate:
        return a.copy(), b.copy()
    pt = np.random.randint(1, len(a))
    c1 = np.concatenate([a[:pt], b[pt:]])
    c2 = np.concatenate([b[:pt], a[pt:]])
    return c1, c2


def mutate(x: FloatArray, rate: float = 0.1, strength: float = 0.1) -> FloatArray:
    """高斯变异."""
    y = x.copy()
    mask = np.random.rand(len(y)) < rate
    y[mask] += np.random.normal(0, strength, mask.sum())
    return y
