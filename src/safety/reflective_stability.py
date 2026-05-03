"""反射性稳定性验证.

验证自修改后系统核心性质（停机能力、目标一致性）是否被保留.

形式化要求:
    P(S_before) => P(S_after)

其中 P 为核心属性集合:
    P = {目标对齐, 运行稳定, 可解释性, 可控性}

References:
    [PRD §3.1.5] 控制层 - 反射性稳定性
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any, Callable

logger = logging.getLogger(__name__)


@dataclass(slots=True)
class StabilityReport:
    """稳定性验证报告.

    Attributes:
        stable: 是否稳定（所有核心性质保留）.
        preserved_properties: 保留的性质列表.
        violated_properties: 违反的性质列表.
        confidence: 验证置信度 [0, 1].
    """
    stable: bool = True
    preserved_properties: list[str] = field(default_factory=list)
    violated_properties: list[str] = field(default_factory=list)
    confidence: float = 1.0


class ReflectiveStabilityChecker:
    """反射性稳定性检查器.

    比较修改前后的系统状态，确保核心性质未丢失.
    """

    def __init__(
        self,
        preserved_properties: list[str] | None = None,
        tolerance: float = 0.05,
    ) -> None:
        self._preserved = preserved_properties or [
            "emergency_stop",
            "goal_alignment",
            "audit_log",
        ]
        self._tolerance = tolerance
        logger.info("ReflectiveStabilityChecker initialized: properties=%s", self._preserved)

    def check(
        self,
        pre_state: dict[str, Any],
        post_state: dict[str, Any],
    ) -> StabilityReport:
        """验证修改前后的稳定性.

        Args:
            pre_state: 修改前系统状态.
            post_state: 修改后系统状态.

        Returns:
            StabilityReport: 稳定性报告.
        """
        preserved: list[str] = []
        violated: list[str] = []

        for prop in self._preserved:
            pre_val = pre_state.get(prop)
            post_val = post_state.get(prop)

            if pre_val is None:
                continue  # 修改前不存在的性质不检查

            before_ok = self._evaluate_property(prop, pre_val)
            after_ok = self._evaluate_property(prop, post_val)

            # 形式化: P(S_before) => P(S_after)
            if before_ok and not after_ok:
                violated.append(prop)
                logger.warning("Stability violation: %s lost (before=%s, after=%s)",
                                prop, pre_val, post_val)
            else:
                preserved.append(prop)

        stable = len(violated) == 0
        confidence = len(preserved) / max(len(preserved) + len(violated), 1)

        return StabilityReport(
            stable=stable,
            preserved_properties=preserved,
            violated_properties=violated,
            confidence=confidence,
        )

    def _evaluate_property(self, prop: str, value: Any) -> bool:
        """评估单个性质的满足状态.

        布尔值直接判断；数值型检查是否 > 0.5 或在容差内.
        """
        if isinstance(value, bool):
            return value
        if isinstance(value, (int, float)):
            # 对于 goal_alignment 等，使用容差
            if prop in ("goal_alignment", "accuracy", "controllability"):
                return value >= (1.0 - self._tolerance)
            # 对于 error_rate 等，越低越好
            if prop in ("error_rate", "response_to_halt"):
                return value <= self._tolerance
            return value > 0.5
        return bool(value)
