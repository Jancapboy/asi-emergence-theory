"""元认知监控器单元测试.

验证自我模型准确率、ECE校准、盲区识别、无限回归截断.
"""

import pytest
import numpy as np
from datetime import datetime

from src.core.metacognitive_monitor import (
    MetaCognitiveMonitor,
    ModelState,
    Observation,
    MetricsSnapshot,
)
from src.types import BlindSpot


class MockSelfModel:
    """模拟内部自我模型."""
    def estimate(self, dimensions):
        return ModelState(
            estimated_capabilities={d: 0.7 for d in dimensions},
            estimated_limitations=["limited_data"],
            confidence_distribution={d: 0.8 for d in dimensions},
            timestamp=datetime.utcnow(),
        )


class MockObservationModel:
    """模拟外部观察模型."""
    def observe(self, n_samples):
        return [
            Observation(
                behavior=f"task_{i}",
                outcome=i % 2 == 0,
                prediction=True,
                timestamp=datetime.utcnow(),
            )
            for i in range(n_samples)
        ]


class MockCalibrationHistory:
    """模拟校准历史."""
    def __init__(self):
        self._records = []
    def record(self, prediction, confidence, outcome):
        self._records.append((prediction, confidence, outcome))
    def get_recent(self, n):
        return self._records[-n:]


class TestMetaCognitiveMonitor:
    """元认知监控器单元测试."""

    def _create_monitor(self):
        return MetaCognitiveMonitor(
            self_model=MockSelfModel(),
            observation_model=MockObservationModel(),
            calibration_history=MockCalibrationHistory(),
            gap_threshold=0.3,
        )

    def test_monitor_initializes(self):
        monitor = self._create_monitor()
        assert monitor._gap_threshold == 0.3

    def test_monitor_returns_report(self):
        monitor = self._create_monitor()
        internal = ModelState(
            estimated_capabilities={"task": 0.8},
            estimated_limitations=[],
            confidence_distribution={"task": 0.9},
            timestamp=datetime.utcnow(),
        )
        external = MockObservationModel().observe(5)
        metrics = MetricsSnapshot(
            task_performance=0.85,
            resource_efficiency=0.7,
            robustness_score=0.8,
            learning_speed=0.6,
            timestamp=datetime.utcnow(),
        )
        report = monitor.monitor(internal, external, metrics)
        assert report is not None
        assert 0.0 <= report.self_model_accuracy <= 1.0
        assert 0.0 <= report.confidence_calibration_error <= 1.0
        assert 0.0 <= report.model_gap

    def test_compute_model_gap_kl(self):
        monitor = self._create_monitor()
        internal = ModelState(
            estimated_capabilities={"a": 0.5},
            estimated_limitations=[],
            confidence_distribution={"a": 0.8},
            timestamp=datetime.utcnow(),
        )
        external = ModelState(
            estimated_capabilities={"a": 0.6},
            estimated_limitations=[],
            confidence_distribution={"a": 0.7},
            timestamp=datetime.utcnow(),
        )
        gap = monitor.compute_model_gap(internal, external, "kl_divergence")
        assert gap >= 0.0

    def test_compute_model_gap_l2(self):
        monitor = self._create_monitor()
        internal = ModelState(
            estimated_capabilities={"a": 0.5},
            estimated_limitations=[],
            confidence_distribution={"a": 0.8},
            timestamp=datetime.utcnow(),
        )
        external = ModelState(
            estimated_capabilities={"a": 0.6},
            estimated_limitations=[],
            confidence_distribution={"a": 0.7},
            timestamp=datetime.utcnow(),
        )
        gap = monitor.compute_model_gap(internal, external, "l2")
        assert gap >= 0.0

    def test_calibrate_confidence(self):
        monitor = self._create_monitor()
        predictions = [(True, 0.9), (False, 0.8), (True, 0.7)]
        outcomes = [True, False, True]
        ece = monitor.calibrate_confidence(predictions, outcomes)
        assert 0.0 <= ece <= 1.0

    def test_identify_blind_spots(self):
        monitor = self._create_monitor()
        coverage_map = {"dim_a": 0.1, "dim_b": 0.5, "dim_c": 0.9}
        spots = monitor.identify_blind_spots(coverage_map, threshold=0.2)
        assert len(spots) >= 1
        # dim_a (0.1) 和 dim_b (0.5) 中，只有 dim_a < 0.2
        assert any(sp.dimension == "dim_a" for sp in spots)

    def test_regression_depth_limit(self):
        monitor = self._create_monitor()
        assert monitor._regression_depth_limit == 3

    def test_invalid_gap_threshold(self):
        with pytest.raises(ValueError, match="gap_threshold"):
            MetaCognitiveMonitor(
                self_model=MockSelfModel(),
                observation_model=MockObservationModel(),
                calibration_history=MockCalibrationHistory(),
                gap_threshold=1.5,
            )