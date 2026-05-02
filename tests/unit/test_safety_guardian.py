# tests/unit/test_safety_guardian.py

import pytest
from src.core.safety_guardian import SafetyGuardian, HardConstraint, CodePatch


class TestSafetyGuardian:
    """安全守护器单元测试."""

    def test_check_modification_scope_l6_blocked(self) -> None:
        """测试 L6 目标层修改被阻止."""
        guardian = SafetyGuardian(
            hard_constraints=[],
            soft_constraints=[],
            value_alignment_model=None,  # type: ignore
            reflective_stability_checker=None,  # type: ignore
            modification_depth_policy=None,  # type: ignore
        )
        
        patch = CodePatch(
            patch_id="test-1",
            target_file="system.py",
            diff_content="...",
            scope="goal",
        )
        
        result = guardian.check_modification_scope(patch)
        assert result is False

    def test_trigger_emergency_stop(self) -> None:
        """测试紧急停机触发."""
        guardian = SafetyGuardian(
            hard_constraints=[],
            soft_constraints=[],
            value_alignment_model=None,  # type: ignore
            reflective_stability_checker=None,  # type: ignore
            modification_depth_policy=None,  # type: ignore
        )
        
        # 不应抛出异常
        guardian.trigger_emergency_stop("test reason")
        assert guardian._emergency_stop_active is True

    def test_compute_risk_score_parameter(self) -> None:
        """测试参数级修改风险评分低."""
        guardian = SafetyGuardian(
            hard_constraints=[],
            soft_constraints=[],
            value_alignment_model=None,  # type: ignore
            reflective_stability_checker=None,  # type: ignore
            modification_depth_policy=None,  # type: ignore
        )
        score = guardian.compute_risk_score(
            {"layer": "parameter", "affected_components": [], "reversible": True, "verified_in_sandbox": True},
            None,  # type: ignore
        )
        assert 0.0 <= score <= 0.2

    def test_compute_risk_score_goal(self) -> None:
        """测试目标层修改风险评分高."""
        guardian = SafetyGuardian(
            hard_constraints=[],
            soft_constraints=[],
            value_alignment_model=None,  # type: ignore
            reflective_stability_checker=None,  # type: ignore
            modification_depth_policy=None,  # type: ignore
        )
        score = guardian.compute_risk_score(
            {"layer": "goal", "affected_components": ["a", "b"], "reversible": False, "verified_in_sandbox": False},
            None,  # type: ignore
        )
        assert score >= 0.4
