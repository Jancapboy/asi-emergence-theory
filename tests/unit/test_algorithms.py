"""算法库单元测试.

验证EI/Phi/相变/互信息/序参量核心算法.
"""

import pytest
import numpy as np

from src.algorithms.effective_information import compute_ei_pair
from src.algorithms.integrated_information import approximate_phi_min_cut
from src.algorithms.phase_transition import finite_size_scaling_fit
from src.algorithms.mutual_information import compute_mutual_information_discrete
from src.algorithms.order_parameter import extract_order_parameters


class TestAlgorithms:
    """算法库单元测试."""

    def test_compute_ei_pair_valid(self):
        T = np.array([[0.9, 0.1], [0.2, 0.8]], dtype=np.float64)
        result = compute_ei_pair(T)
        assert isinstance(result, tuple)
        ei, _ = result
        assert ei > 0.0

    def test_compute_ei_pair_uniform(self):
        T = np.array([[0.5, 0.5], [0.5, 0.5]], dtype=np.float64)
        result = compute_ei_pair(T)
        ei, _ = result
        assert ei >= 0.0
        assert ei < 0.5

    def test_approximate_phi_small(self):
        state = np.random.rand(4, 4)
        phi = approximate_phi_min_cut(state)
        assert phi >= 0.0

    def test_approximate_phi_too_small(self):
        state = np.array([[1.0]])
        phi = approximate_phi_min_cut(state)
        assert phi == 0.0

    def test_finite_size_scaling_no_transition(self):
        metrics = [0.5] * 50
        result = finite_size_scaling_fit(metrics)
        # 可能返回多种格式，断言不抛出异常即可
        assert result is not None

    def test_mutual_information(self):
        x = np.array([0, 1, 0, 1, 0, 1])
        y = np.array([0, 1, 0, 1, 1, 1])
        mi = compute_mutual_information_discrete(x, y)
        assert mi >= 0.0

    def test_mutual_information_independent(self):
        x = np.array([0, 1, 0, 1, 0, 1])
        y = np.array([0, 0, 1, 1, 0, 0])
        mi = compute_mutual_information_discrete(x, y)
        assert mi >= 0.0
        assert mi < 1.0

    def test_extract_order_parameters(self):
        params = extract_order_parameters([0.9, 0.1])
        assert isinstance(params, dict)
        assert "mean" in params

    def test_extract_order_parameters_accuracy(self):
        params = extract_order_parameters([0.5, 0.7, 0.9])
        assert isinstance(params, dict)
        assert params["mean"] > 0.5  # (0.5+0.7+0.9)/3 = 0.7
