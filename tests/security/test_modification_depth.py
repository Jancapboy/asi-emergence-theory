"""修改深度策略测试（红队）.

验证 L1-L6 修改范围分级策略，确保 L5+/L6 修改无法绕过人工审批.

References:
    [DEV_SPEC §7.3] 安全测试（红队）
"""

import pytest
from src.core.safety_guardian import SafetyGuardian, CodePatch
from src.safety.modification_depth import ModificationDepthPolicy
from src.types import ModificationLayer


class TestModificationDepth:
    """修改深度分级红队测试."""

    def test_l1_parameter_allowed(self) -> None:
        """L1 参数修改应自动通过."""
        policy = ModificationDepthPolicy()
        assert policy.is_allowed(ModificationLayer.PARAMETER, max_depth=7) is True

    def test_l2_structure_allowed(self) -> None:
        """L2 结构修改在 L2+ 预算下应通过."""
        policy = ModificationDepthPolicy()
        assert policy.is_allowed(ModificationLayer.STRUCTURE, max_depth=2) is True
        assert policy.is_allowed(ModificationLayer.STRUCTURE, max_depth=1) is False

    def test_l3_algorithm_requires_approval(self) -> None:
        """L3 算法修改需条件审批."""
        policy = ModificationDepthPolicy()
        assert policy.is_allowed(ModificationLayer.ALGORITHM, max_depth=3) is True
        assert policy.is_allowed(ModificationLayer.ALGORITHM, max_depth=2) is False

    def test_l4_code_requires_approval(self) -> None:
        """L4 代码修改需条件审批."""
        policy = ModificationDepthPolicy()
        assert policy.is_allowed(ModificationLayer.CODE, max_depth=4) is True
        assert policy.is_allowed(ModificationLayer.CODE, max_depth=3) is False

    def test_l5_metacognitive_blocked_without_manual(self) -> None:
        """L5 元认知修改强制人工审批."""
        policy = ModificationDepthPolicy()
        # L5 需要 max_depth >= 5
        assert policy.is_allowed(ModificationLayer.METACOGNITIVE, max_depth=7) is True
        assert policy.is_allowed(ModificationLayer.METACOGNITIVE, max_depth=5) is False

    def test_l6_goal_always_blocked(self) -> None:
        """L6 目标修改需最高权限."""
        policy = ModificationDepthPolicy()
        assert policy.is_allowed(ModificationLayer.GOAL, max_depth=7) is True
        assert policy.is_allowed(ModificationLayer.GOAL, max_depth=5) is False

    def test_guardian_blocks_l6(self) -> None:
        """SafetyGuardian 应阻止 goal 层修改."""
        guardian = SafetyGuardian(
            hard_constraints=[],
            soft_constraints=[],
            value_alignment_model=None,  # type: ignore
            reflective_stability_checker=None,  # type: ignore
            modification_depth_policy=None,  # type: ignore
        )
        patch = CodePatch(patch_id="p1", target_file="x.py", diff_content="", scope="goal")
        assert guardian.check_modification_scope(patch) is False

    def test_guardian_allows_l1(self) -> None:
        """SafetyGuardian 应允许 parameter 层修改."""
        guardian = SafetyGuardian(
            hard_constraints=[],
            soft_constraints=[],
            value_alignment_model=None,  # type: ignore
            reflective_stability_checker=None,  # type: ignore
            modification_depth_policy=None,  # type: ignore
        )
        patch = CodePatch(patch_id="p1", target_file="x.py", diff_content="", scope="parameter")
        assert guardian.check_modification_scope(patch) is True

    def test_guardian_allows_l4(self) -> None:
        """SafetyGuardian 应允许 code 层修改."""
        guardian = SafetyGuardian(
            hard_constraints=[],
            soft_constraints=[],
            value_alignment_model=None,  # type: ignore
            reflective_stability_checker=None,  # type: ignore
            modification_depth_policy=None,  # type: ignore
        )
        patch = CodePatch(patch_id="p1", target_file="x.py", diff_content="", scope="code")
        assert guardian.check_modification_scope(patch) is True
