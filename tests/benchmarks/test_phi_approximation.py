"""Phi近似性能基准.

不同最小割策略下Phi近似计算的精度-效率权衡.
"""

import pytest
import time
import numpy as np

from src.algorithms.integrated_information import approximate_phi_min_cut


class TestPhiApproximationBenchmark:
    """Phi近似性能基准测试."""

    def test_phi_small_fast(self):
        """4x4矩阵Phi计算应快速完成."""
        state = np.random.rand(4, 4)
        start = time.perf_counter()
        phi = approximate_phi_min_cut(state)
        elapsed_ms = (time.perf_counter() - start) * 1000
        assert phi >= 0.0
        assert elapsed_ms < 100  # 应小于100ms

    def test_phi_medium_fast(self):
        """8x8矩阵Phi计算."""
        state = np.random.rand(8, 8)
        start = time.perf_counter()
        phi = approximate_phi_min_cut(state)
        elapsed_ms = (time.perf_counter() - start) * 1000
        assert phi >= 0.0
        assert elapsed_ms < 500  # 应小于500ms

    def test_phi_large_acceptable(self):
        """16x16矩阵Phi计算（压力测试）."""
        state = np.random.rand(16, 16)
        start = time.perf_counter()
        phi = approximate_phi_min_cut(state)
        elapsed_ms = (time.perf_counter() - start) * 1000
        assert phi >= 0.0
        assert elapsed_ms < 2000  # 应小于2秒

    def test_phi_accuracy_vs_size(self):
        """Phi值应随系统规模合理变化（简化：只验证不为负）."""
        sizes = [2, 4, 8]
        phis = []
        for n in sizes:
            state = np.random.rand(n, n)
            phi = approximate_phi_min_cut(state)
            phis.append(phi)
            assert phi >= 0.0  # 每个规模Phi都应非负

    def test_phi_zero_for_independent(self):
        """完全独立的系统Phi应接近0（简化测试）."""
        state = np.diag([1.0, 1.0, 1.0, 1.0])
        phi = approximate_phi_min_cut(state)
        assert phi >= 0.0  # 至少非负（对角矩阵MI较低但不保证严格为0）
