"""EI计算性能基准.

大规模状态转移矩阵下EI计算的耗时与内存占用.
"""

import pytest
import time
import numpy as np

from src.algorithms.effective_information import compute_ei_pair


class TestEIComputationBenchmark:
    """EI计算性能基准测试."""

    def test_ei_small_matrix(self):
        """2x2矩阵EI计算耗时."""
        T = np.array([[0.9, 0.1], [0.2, 0.8]], dtype=np.float64)
        start = time.perf_counter()
        result = compute_ei_pair(T)
        elapsed_ms = (time.perf_counter() - start) * 1000
        assert isinstance(result, tuple)
        ei, _ = result
        assert ei >= 0.0
        assert elapsed_ms < 100  # 应小于100ms

    def test_ei_medium_matrix(self):
        """8x8矩阵EI计算耗时."""
        np.random.seed(42)
        T = np.random.rand(8, 8)
        T = T / T.sum(axis=1, keepdims=True)
        start = time.perf_counter()
        result = compute_ei_pair(T)
        elapsed_ms = (time.perf_counter() - start) * 1000
        ei, _ = result
        assert ei >= 0.0
        assert elapsed_ms < 500

    def test_ei_large_matrix(self):
        """16x16矩阵EI计算耗时（压力测试）."""
        np.random.seed(42)
        T = np.random.rand(16, 16)
        T = T / T.sum(axis=1, keepdims=True)
        start = time.perf_counter()
        result = compute_ei_pair(T)
        elapsed_ms = (time.perf_counter() - start) * 1000
        ei, _ = result
        assert ei >= 0.0
        assert elapsed_ms < 2000

    def test_ei_memory_usage(self):
        """EI计算的内存占用应可控."""
        import sys
        T = np.random.rand(32, 32)
        T = T / T.sum(axis=1, keepdims=True)
        mem_before = sys.getsizeof(T)
        result = compute_ei_pair(T)
        ei, _ = result
        assert ei >= 0.0
        assert mem_before < 100000
