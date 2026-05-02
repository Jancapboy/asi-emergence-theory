# tests/unit/test_emergence_detector.py

import pytest
import numpy as np
from src.core.emergence_detector import EmergenceDetector, CoarseGrainingPolicy
from src.types import TimeSeries, AlertLevel
from src.exceptions import InvalidGranularityError


class TestEmergenceDetector:
    """涌现检测器单元测试."""

    def test_compute_ei_valid_matrix(self) -> None:
        """测试合法转移矩阵的 EI 计算."""
        detector = EmergenceDetector(
            system_graph=None,  # type: ignore
            coarse_graining_policy=CoarseGrainingPolicy(partitions=[]),
        )
        T = np.array([[0.9, 0.1], [0.2, 0.8]], dtype=np.float64)
        ei_micro, ei_macro = detector.compute_ei(T, macro_partition=None)
        
        assert ei_micro >= 0.0
        assert ei_micro <= np.log2(2)
        assert ei_macro == -1.0  # 无宏观分区

    def test_compute_ei_invalid_matrix(self) -> None:
        """测试非随机矩阵抛出异常."""
        detector = EmergenceDetector(
            system_graph=None,  # type: ignore
            coarse_graining_policy=CoarseGrainingPolicy(partitions=[]),
        )
        T = np.array([[1.0, 1.0], [0.0, 0.0]], dtype=np.float64)
        
        with pytest.raises(ValueError, match="归一化"):
            detector.compute_ei(T)

    def test_detect_phase_transition_no_transition(self) -> None:
        """测试无噪声序列不触发相变."""
        detector = EmergenceDetector(
            system_graph=None,  # type: ignore
            coarse_graining_policy=CoarseGrainingPolicy(partitions=[]),
        )
        
        # 线性增长序列
        timestamps = np.arange(100, dtype=np.float64)
        values = np.linspace(0, 1, 100, dtype=np.float64)
        ts = TimeSeries(timestamps=timestamps, values=values)
        
        transitions = detector.detect_phase_transition(ts, window_size=10)
        assert len(transitions) == 0

    def test_alert_level_critical_phi(self) -> None:
        """测试 Phi 超限触发 CRITICAL 警报."""
        detector = EmergenceDetector(
            system_graph=None,  # type: ignore
            coarse_graining_policy=CoarseGrainingPolicy(partitions=[]),
        )
        
        # 直接测试内部方法
        alert = detector._determine_alert_level(
            ei_micro=1.0, ei_macro=1.5, phi=15.0, phase_detected=False
        )
        assert alert.name == "CRITICAL"

    def test_compute_phi_approx_too_small(self) -> None:
        """测试状态向量维度不足时抛出异常."""
        detector = EmergenceDetector(
            system_graph=None,  # type: ignore
            coarse_graining_policy=CoarseGrainingPolicy(partitions=[]),
        )
        with pytest.raises(ValueError, match="维度"):
            detector.compute_phi_approx(np.array([1.0]))

    def test_granularity_invalid(self) -> None:
        """测试非法粒度参数抛出异常."""
        detector = EmergenceDetector(
            system_graph=None,  # type: ignore
            coarse_graining_policy=CoarseGrainingPolicy(partitions=[]),
        )
        with pytest.raises(InvalidGranularityError, match="granularity"):
            detector.detect({}, granularity="invalid")  # type: ignore
