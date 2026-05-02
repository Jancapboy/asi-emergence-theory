# tests/unit/test_recursive_improver.py

import pytest
import numpy as np
from src.core.recursive_improver import RecursiveImprover, GapAnalysis, ImprovementBudget, ImprovementStrategy
from src.types import ModificationScope, ModificationLayer


class TestRecursiveImprover:
    """递归改进器单元测试."""

    def test_select_strategy_empty_gap(self) -> None:
        """测试空差距向量抛出异常."""
        improver = RecursiveImprover(
            system_state_manager=None,  # type: ignore
            safety_validator=None,  # type: ignore
            modification_registry=None,  # type: ignore
        )
        
        with pytest.raises(ValueError, match="不能为空"):
            improver.select_strategy(
                gap_vector=np.array([]),
                available_strategies=[],
                budget=ImprovementBudget(
                    max_compute_hours=1.0,
                    max_energy_kwh=1.0,
                    max_modification_depth=2,
                ),
            )

    def test_self_modify_l3_blocked(self) -> None:
        """测试 L3+ 修改被阻止."""
        improver = RecursiveImprover(
            system_state_manager=None,  # type: ignore
            safety_validator=None,  # type: ignore
            modification_registry=None,  # type: ignore
        )
        
        with pytest.raises(Exception, match="L3+"):
            improver.self_modify(
                target="test_component",
                scope=ModificationScope.L3_ALGORITHM,
            )

    def test_select_strategy_valid(self) -> None:
        """测试有效策略选择."""
        improver = RecursiveImprover(
            system_state_manager=None,  # type: ignore
            safety_validator=None,  # type: ignore
            modification_registry=None,  # type: ignore
        )
        strategy = ImprovementStrategy(
            strategy_id="s1",
            name="test",
            target_layer=ModificationLayer.PARAMETER,
            expected_performance_delta=0.5,
            estimated_risk_score=0.1,
            resource_cost=0.5,
        )
        result = improver.select_strategy(
            gap_vector=np.array([1.0, 0.5]),
            available_strategies=[strategy],
            budget=ImprovementBudget(
                max_compute_hours=1.0,
                max_energy_kwh=1.0,
                max_modification_depth=2,
            ),
        )
        assert result.strategy_id == "s1"

    def test_self_modify_empty_target(self) -> None:
        """测试空目标抛出异常."""
        improver = RecursiveImprover(
            system_state_manager=None,  # type: ignore
            safety_validator=None,  # type: ignore
            modification_registry=None,  # type: ignore
        )
        with pytest.raises(ValueError, match="不能为空"):
            improver.self_modify(target="", scope=ModificationScope.L1_PARAMETER)
