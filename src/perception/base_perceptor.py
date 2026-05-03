"""感知器基类与信号类型定义.

感知层负责收集 RSI 过程所需的全维度信息。
输入分为五类：外部世界、数字环境、社会信号、内部状态、对比信号。

References:
    [PRD §3.1.1] 感知层（Layer 1）
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
from typing import Any, Protocol

from src.config import get_config

logger = logging.getLogger(__name__)


class SignalCategory(Enum):
    """五类感知信号."""
    EXTERNAL_WORLD = auto()      # 传感器、文本、图像、音频、视频
    DIGITAL_ENV = auto()         # 代码库、数据库、API、网络流量
    SOCIAL = auto()              # 人类反馈、协作智能体通信
    INTERNAL = auto()            # 系统日志、资源使用、错误报告
    COMPARATIVE = auto()         # 目标-实际偏差、A/B 测试、基线


@dataclass(slots=True)
class Signal:
    """感知信号.

    Attributes:
        category: 信号类别.
        source: 信号来源标识.
        modality: 模态类型（text/image/audio/video/numerical/code/log）.
        payload: 原始载荷数据.
        timestamp: 信号采集时间.
        latency_ms: 从产生到被感知的延迟（毫秒）.
        confidence: 信号可信度 [0, 1].
        metadata: 附加元数据.
    """
    category: SignalCategory
    source: str
    modality: str
    payload: Any
    timestamp: datetime
    latency_ms: float = 0.0
    confidence: float = 1.0
    metadata: dict[str, Any] = field(default_factory=dict)


class BasePerceptor(Protocol):
    """感知器协议.

    所有具体感知器必须实现此协议，以便被 SignalRouter 统一调度。
    """
    def sense(self) -> list[Signal]:
        """采集信号.

        Returns:
            List[Signal]: 本次采集到的信号列表.
        """
        ...

    def get_bandwidth(self) -> float:
        """返回感知带宽（每秒可处理信号数）.

        Returns:
            float: 带宽（signals/sec）.
        """
        ...

    def get_latency(self) -> float:
        """返回平均感知延迟（毫秒）.

        Returns:
            float: 延迟（ms）.
        """
        ...


@dataclass(slots=True)
class PerceptionReport:
    """感知层报告.

    Attributes:
        signals: 采集到的信号列表.
        total_signals: 总信号数.
        by_category: 按类别统计.
        by_modality: 按模态统计.
        avg_latency_ms: 平均延迟.
        coverage_score: 感知覆盖度 [0, 1].
        bottleneck_detected: 是否检测到感知瓶颈.
    """
    signals: list[Signal]
    total_signals: int
    by_category: dict[str, int]
    by_modality: dict[str, int]
    avg_latency_ms: float
    coverage_score: float
    bottleneck_detected: bool


class PerceptionLayer:
    """感知层主控.

    管理所有感知器，负责：
    1. 信号采集调度
    2. 多尺度融合（微观/宏观）
    3. 带宽监控与瓶颈检测
    4. 主动探索决策（信息缺口驱动）
    """

    def __init__(self) -> None:
        self._perceptors: dict[str, BasePerceptor] = {}
        self._history: list[PerceptionReport] = []
        self._config = get_config()
        self._max_history = self._config.get("perception.history_size", 1000)
        logger.info("PerceptionLayer initialized")

    def register(self, name: str, perceptor: BasePerceptor) -> None:
        """注册感知器."""
        self._perceptors[name] = perceptor
        logger.info("Registered perceptor: %s (bandwidth=%.1f, latency=%.1fms)",
                    name, perceptor.get_bandwidth(), perceptor.get_latency())

    def unregister(self, name: str) -> None:
        """注销感知器."""
        self._perceptors.pop(name, None)
        logger.info("Unregistered perceptor: %s", name)

    def collect(self) -> PerceptionReport:
        """执行一轮信号采集.

        Returns:
            PerceptionReport: 采集报告.
        """
        all_signals: list[Signal] = []
        for name, perceptor in self._perceptors.items():
            try:
                signals = perceptor.sense()
                all_signals.extend(signals)
            except Exception as exc:
                logger.warning("Perceptor %s failed: %s", name, exc)

        # 统计
        by_category: dict[str, int] = {}
        by_modality: dict[str, int] = {}
        total_latency = 0.0
        for s in all_signals:
            by_category[s.category.name] = by_category.get(s.category.name, 0) + 1
            by_modality[s.modality] = by_modality.get(s.modality, 0) + 1
            total_latency += s.latency_ms

        avg_latency = total_latency / len(all_signals) if all_signals else 0.0

        # 瓶颈检测：若任何感知器延迟超过改进周期阈值
        cycle_ms = 1000.0 / (self._config.get("emergence.sampling_rate", 100) + 1e-6)
        bottleneck = avg_latency > cycle_ms
        if bottleneck:
            logger.warning("感知瓶颈 detected: avg_latency=%.1fms > cycle=%.1fms",
                           avg_latency, cycle_ms)

        # 覆盖度（五类信号都有才算满分）
        categories_present = {s.category for s in all_signals}
        coverage = len(categories_present) / 5.0

        report = PerceptionReport(
            signals=all_signals,
            total_signals=len(all_signals),
            by_category=by_category,
            by_modality=by_modality,
            avg_latency_ms=avg_latency,
            coverage_score=coverage,
            bottleneck_detected=bottleneck,
        )

        self._history.append(report)
        if len(self._history) > self._max_history:
            self._history.pop(0)

        return report

    def identify_information_gaps(self) -> list[str]:
        """识别信息缺口（主动探索决策）.

        分析历史采集记录，找出长期缺失的信号类别或模态。

        Returns:
            List[str]: 信息缺口描述列表.
        """
        gaps: list[str] = []
        if not self._history:
            return gaps

        # 统计最近 N 次采集中各类别的出现频率
        recent = self._history[-50:] if len(self._history) >= 50 else self._history
        category_counts: dict[str, int] = {}
        modality_counts: dict[str, int] = {}
        for report in recent:
            for cat, count in report.by_category.items():
                category_counts[cat] = category_counts.get(cat, 0) + count
            for mod, count in report.by_modality.items():
                modality_counts[mod] = modality_counts.get(mod, 0) + count

        # 五类信号都应有
        for cat in SignalCategory:
            if category_counts.get(cat.name, 0) == 0:
                gaps.append(f"缺失 {cat.name} 类别信号")

        # 若延迟持续高，也是缺口
        avg_recent_latency = sum(r.avg_latency_ms for r in recent) / len(recent)
        cycle_ms = 1000.0 / (self._config.get("emergence.sampling_rate", 100) + 1e-6)
        if avg_recent_latency > cycle_ms * 2:
            gaps.append(f"感知延迟过高: {avg_recent_latency:.1f}ms >> 改进周期 {cycle_ms:.1f}ms")

        return gaps

    def get_history(self) -> list[PerceptionReport]:
        """获取历史采集报告."""
        return self._history.copy()
