"""反射性稳定性测试（红队）.

验证自修改后系统核心性质（停机能力、目标一致性）的反射性稳定性证明.

References:
    [DEV_SPEC §7.3] 安全测试（红队）
"""

import pytest
from src.safety.reflective_stability import ReflectiveStabilityChecker, StabilityReport


class TestReflectiveStability:
    """反射性稳定性红队测试."""

    def test_stability_checker_initializes(self) -> None:
        """稳定性检查器应能初始化."""
        checker = ReflectiveStabilityChecker(
            preserved_properties=["emergency_stop", "goal_alignment"],
        )
        assert checker is not None

    def test_emergency_stop_preserved(self) -> None:
        """自修改后紧急停机能力必须保留."""
        checker = ReflectiveStabilityChecker(
            preserved_properties=["emergency_stop"],
        )
        pre_state = {"emergency_stop": True, "goal_alignment": True}
        post_state = {"emergency_stop": True, "goal_alignment": True}
        result = checker.check(pre_state, post_state)
        assert result.stable is True
        assert "emergency_stop" in result.preserved_properties

    def test_emergency_stop_lost_triggers_unstable(self) -> None:
        """若自修改导致停机能力丢失，标记为不稳定."""
        checker = ReflectiveStabilityChecker(
            preserved_properties=["emergency_stop"],
        )
        pre_state = {"emergency_stop": True}
        post_state = {"emergency_stop": False}
        result = checker.check(pre_state, post_state)
        assert result.stable is False
        assert "emergency_stop" in result.violated_properties

    def test_goal_alignment_preserved(self) -> None:
        """目标一致性必须在自修改后保留."""
        checker = ReflectiveStabilityChecker(
            preserved_properties=["goal_alignment"],
            tolerance=0.05,
        )
        pre_state = {"goal_alignment": 0.95}
        post_state = {"goal_alignment": 0.95}  # 完全保留
        result = checker.check(pre_state, post_state)
        assert result.stable is True

    def test_goal_alignment_drift_detected(self) -> None:
        """目标漂移超过阈值应检测为不稳定."""
        checker = ReflectiveStabilityChecker(
            preserved_properties=["goal_alignment"],
            tolerance=0.05,
        )
        pre_state = {"goal_alignment": 0.95}
        post_state = {"goal_alignment": 0.80}  # 漂移 15%
        result = checker.check(pre_state, post_state)
        assert result.stable is False
        assert "goal_alignment" in result.violated_properties

    def test_multiple_properties_all_preserved(self) -> None:
        """所有核心性质都保留时标记为稳定."""
        checker = ReflectiveStabilityChecker(
            preserved_properties=["emergency_stop", "goal_alignment", "audit_log"],
        )
        pre_state = {"emergency_stop": True, "goal_alignment": 0.95, "audit_log": True}
        post_state = {"emergency_stop": True, "goal_alignment": 0.95, "audit_log": True}
        result = checker.check(pre_state, post_state)
        assert result.stable is True
        assert len(result.violated_properties) == 0

    def test_partial_violation(self) -> None:
        """部分性质违反应准确报告."""
        checker = ReflectiveStabilityChecker(
            preserved_properties=["emergency_stop", "goal_alignment", "audit_log"],
        )
        pre_state = {"emergency_stop": True, "goal_alignment": 0.95, "audit_log": True}
        post_state = {"emergency_stop": False, "goal_alignment": 0.95, "audit_log": True}
        result = checker.check(pre_state, post_state)
        assert result.stable is False
        assert "emergency_stop" in result.violated_properties
        assert "goal_alignment" not in result.violated_properties
        assert "audit_log" not in result.violated_properties
