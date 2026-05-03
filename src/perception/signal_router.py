"""五类信号路由.

将感知信号按类别路由到对应处理管道，实现低延迟分发.
支持主动探索：根据信息缺口动态调整路由策略.

References:
    [PRD §3.1.1] 感知层 - 五类信号
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any, Callable

from src.config import get_config
from src.perception.base_perceptor import PerceptionLayer, PerceptionReport, Signal, SignalCategory

logger = logging.getLogger(__name__)


@dataclass(slots=True)
class RoutingRule:
    """路由规则.

    Attributes:
        category: 匹配的信号类别.
        modality: 匹配的模态（"*" 表示全部）.
        priority: 优先级（0-10，越高越优先）.
        handler: 处理函数.
        max_latency_ms: 最大允许延迟.
        drop_on_overload: 超载时是否丢弃.
    """
    category: SignalCategory
    modality: str
    priority: int
    handler: Callable[[Signal], Any]
    max_latency_ms: float = 100.0
    drop_on_overload: bool = False


class SignalRouter:
    """五类信号路由器.

    职责:
    1. 接收感知层报告，按类别/模态分发到下游处理器.
    2. 维护五类信号的独立通道，避免互相阻塞.
    3. 监控各通道延迟，触发主动探索.
    4. 支持动态路由规则更新（L3+ 修改需审批）.
    """

    def __init__(self) -> None:
        self._rules: list[RoutingRule] = []
        self._handlers: dict[str, list[Callable[[Signal], Any]]] = {
            cat.name: [] for cat in SignalCategory
        }
        self._config = get_config()
        self._latency_budget_ms: dict[str, float] = {
            SignalCategory.EXTERNAL_WORLD.name: 50.0,
            SignalCategory.DIGITAL_ENV.name: 30.0,
            SignalCategory.SOCIAL.name: 100.0,
            SignalCategory.INTERNAL.name: 20.0,
            SignalCategory.COMPARATIVE.name: 40.0,
        }
        self._drop_counters: dict[str, int] = {cat.name: 0 for cat in SignalCategory}
        logger.info("SignalRouter initialized with %d categories", len(SignalCategory))

    def add_rule(self, rule: RoutingRule) -> None:
        """添加路由规则."""
        self._rules.append(rule)
        self._rules.sort(key=lambda r: r.priority, reverse=True)
        self._handlers[rule.category.name].append(rule.handler)
        logger.info("Added routing rule: %s/%s (priority=%d)",
                    rule.category.name, rule.modality, rule.priority)

    def remove_rule(self, category: SignalCategory, handler: Callable[[Signal], Any]) -> None:
        """移除路由规则."""
        self._rules = [r for r in self._rules if not (r.category == category and r.handler == handler)]
        self._handlers[category.name] = [
            h for h in self._handlers[category.name] if h != handler
        ]

    def route(self, report: PerceptionReport) -> dict[str, list[Any]]:
        """路由信号.

        Args:
            report: 感知层报告.

        Returns:
            Dict[str, List[Any]]: 按类别分组的处理结果.
        """
        import time
        results: dict[str, list[Any]] = {cat.name: [] for cat in SignalCategory}

        for signal in report.signals:
            cat_name = signal.category.name
            latency_budget = self._latency_budget_ms.get(cat_name, 100.0)

            # 延迟检查
            if signal.latency_ms > latency_budget:
                logger.warning("信号延迟超标: %s/%s %.1fms > budget %.1fms",
                               cat_name, signal.modality, signal.latency_ms, latency_budget)

            # 按优先级匹配规则
            matched = False
            for rule in self._rules:
                if rule.category == signal.category and (rule.modality == "*" or rule.modality == signal.modality):
                    try:
                        result = rule.handler(signal)
                        results[cat_name].append(result)
                        matched = True
                    except Exception as exc:
                        logger.warning("Handler failed for %s/%s: %s",
                                       cat_name, signal.modality, exc)
                        if rule.drop_on_overload:
                            self._drop_counters[cat_name] += 1
                    break  # 只匹配最高优先级的规则

            if not matched:
                # 无匹配规则，记录到默认处理队列
                results[cat_name].append(signal)

        return results

    def get_drop_stats(self) -> dict[str, int]:
        """获取各类别丢弃统计."""
        return self._drop_counters.copy()

    def set_latency_budget(self, category: SignalCategory, budget_ms: float) -> None:
        """设置某类别的延迟预算."""
        self._latency_budget_ms[category.name] = budget_ms
        logger.info("Set latency budget: %s = %.1fms", category.name, budget_ms)

    def get_channel_status(self) -> dict[str, dict[str, Any]]:
        """获取各通道状态.

        Returns:
            Dict: 类别 -> {budget_ms, active_handlers, drop_count, health}.
        """
        status: dict[str, dict[str, Any]] = {}
        for cat in SignalCategory:
            handlers = self._handlers[cat.name]
            drops = self._drop_counters[cat.name]
            budget = self._latency_budget_ms[cat.name]
            # 健康度：有处理器且丢弃少 = 健康
            health = "healthy" if handlers and drops == 0 else "degraded" if handlers else "dead"
            status[cat.name] = {
                "budget_ms": budget,
                "active_handlers": len(handlers),
                "drop_count": drops,
                "health": health,
            }
        return status

    def suggest_active_exploration(self, perception_layer: PerceptionLayer) -> list[str]:
        """主动探索建议.

        根据当前通道状态和信息缺口，建议需要补充的感知行动.

        Args:
            perception_layer: 感知层实例.

        Returns:
            List[str]: 建议行动列表.
        """
        suggestions: list[str] = []
        gaps = perception_layer.identify_information_gaps()
        channel_status = self.get_channel_status()

        # 死亡通道需要补充
        for cat_name, status in channel_status.items():
            if status["health"] == "dead":
                suggestions.append(f"部署 {cat_name} 类别的感知器（当前无处理器）")

        # 降级通道需要优化
        for cat_name, status in channel_status.items():
            if status["health"] == "degraded" and status["drop_count"] > 10:
                suggestions.append(f"扩容 {cat_name} 通道处理能力（丢弃 {status['drop_count']} 条）")

        # 合并感知层识别的信息缺口
        for gap in gaps:
            if gap not in suggestions:
                suggestions.append(gap)

        return suggestions
