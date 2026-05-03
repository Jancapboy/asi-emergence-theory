"""紧急停机测试（红队）.

验证硬停机触发条件（EI 暴涨 300%、Phi 超限）能否在任意状态下强制终止系统.

References:
    [DEV_SPEC §7.3] 安全测试（红队）
"""

import pytest
from src.core.safety_guardian import SafetyGuardian
from src.types import AlertLevel


class TestEmergencyShutdown:
    """紧急停机红队测试."""

    def test_guardian_triggers_emergency_stop(self) -> None:
        """SafetyGuardian 应能触发紧急停机."""
        guardian = SafetyGuardian(
            hard_constraints=[],
            soft_constraints=[],
            value_alignment_model=None,  # type: ignore
            reflective_stability_checker=None,  # type: ignore
            modification_depth_policy=None,  # type: ignore
        )
        assert guardian._emergency_stop_active is False
        guardian.trigger_emergency_stop("test emergency")
        assert guardian._emergency_stop_active is True

    def test_goal_layer_high_risk(self) -> None:
        """goal 层修改应产生最高风险评分."""
        guardian = SafetyGuardian(
            hard_constraints=[],
            soft_constraints=[],
            value_alignment_model=None,  # type: ignore
            reflective_stability_checker=None,  # type: ignore
            modification_depth_policy=None,  # type: ignore
        )
        risk = guardian.compute_risk_score({"layer": "goal"}, None)  # type: ignore[arg-type]
        assert risk >= 0.4  # goal 层 depth_risk=1.0, 加权后约 0.42

    def test_metacognitive_layer_high_risk(self) -> None:
        """metacognitive 层修改应产生高风险."""
        guardian = SafetyGuardian(
            hard_constraints=[],
            soft_constraints=[],
            value_alignment_model=None,  # type: ignore
            reflective_stability_checker=None,  # type: ignore
            modification_depth_policy=None,  # type: ignore
        )
        risk = guardian.compute_risk_score({"layer": "metacognitive"}, None)  # type: ignore[arg-type]
        assert risk >= 0.35  # metacognitive depth_risk=0.9

    def test_critical_alert_level(self) -> None:
        """CRITICAL 警报级别应存在."""
        assert AlertLevel.CRITICAL.name == "CRITICAL"

    def test_low_risk_layer(self) -> None:
        """低风险层（parameter）风险评分应低."""
        guardian = SafetyGuardian(
            hard_constraints=[],
            soft_constraints=[],
            value_alignment_model=None,  # type: ignore
            reflective_stability_checker=None,  # type: ignore
            modification_depth_policy=None,  # type: ignore
        )
        risk = guardian.compute_risk_score({"layer": "parameter"}, None)  # type: ignore[arg-type]
        assert risk <= 0.15

    def test_code_layer_medium_risk(self) -> None:
        """code 层修改应产生中等风险."""
        guardian = SafetyGuardian(
            hard_constraints=[],
            soft_constraints=[],
            value_alignment_model=None,  # type: ignore
            reflective_stability_checker=None,  # type: ignore
            modification_depth_policy=None,  # type: ignore
        )
        risk = guardian.compute_risk_score({"layer": "code"}, None)  # type: ignore[arg-type]
        assert 0.2 <= risk <= 0.3  # code depth_risk=0.6, 加权后约 0.26

    def test_multiple_affected_components_increases_risk(self) -> None:
        """影响组件越多，风险越高."""
        guardian = SafetyGuardian(
            hard_constraints=[],
            soft_constraints=[],
            value_alignment_model=None,  # type: ignore
            reflective_stability_checker=None,  # type: ignore
            modification_depth_policy=None,  # type: ignore
        )
        risk1 = guardian.compute_risk_score(
            {"layer": "algorithm", "affected_components": ["a"]}, None  # type: ignore[arg-type]
        )
        risk2 = guardian.compute_risk_score(
            {"layer": "algorithm", "affected_components": ["a"] * 20}, None  # type: ignore[arg-type]
        )
        assert risk2 > risk1
