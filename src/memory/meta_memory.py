"""元记忆.

记录系统对自身记忆能力的认知（哪些记得、哪些忘了、记得多牢），
支持记忆资源分配策略优化.

References:
    [PRD §3.1.4] 记忆层 - 元记忆
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any

from src.memory.base_memory import BaseMemory, MemoryRecord, MemoryType

logger = logging.getLogger(__name__)


@dataclass(slots=True)
class MemoryBelief:
    """记忆信念.

    系统对某条记忆的认知状态.

    Attributes:
        record_id: 对应记忆记录 ID.
        believed_exists: 系统是否认为该记忆存在.
        believed_accuracy: 系统认为该记忆的准确度 [0, 1].
        believed_stability: 系统认为该记忆的稳定性 [0, 1].
        last_confirmed: 最后确认时间.
        confirmation_count: 确认次数.
        contradiction_count: 矛盾次数.
    """
    record_id: str
    believed_exists: bool = True
    believed_accuracy: float = 1.0
    believed_stability: float = 1.0
    last_confirmed: datetime | None = None
    confirmation_count: int = 0
    contradiction_count: int = 0


class MetaMemory(BaseMemory):
    """元记忆.

    维护系统对记忆的认知，负责：
    1. 记忆可靠性评估：哪些记忆可信？
    2. 遗忘曲线追踪：预测何时会忘记
    3. 认知资源分配：将计算资源倾斜到高不确定性记忆
    4. 记忆边界感知：知道"我不知道什么"
    """

    def __init__(self) -> None:
        self._beliefs: dict[str, MemoryBelief] = {}
        self._forget_count = 0
        self._consolidation_count = 0
        self._decay_half_life = timedelta(hours=24)  # 24 小时半衰期
        logger.info("MetaMemory initialized")

    def store(self, record: MemoryRecord) -> None:
        """记录对某条记忆的认知."""
        if isinstance(record.content, MemoryBelief):
            belief = record.content
        else:
            # 为新记忆创建默认信念
            belief = MemoryBelief(
                record_id=record.record_id,
                believed_exists=True,
                believed_accuracy=record.importance,
                believed_stability=1.0,
                last_confirmed=record.timestamp,
                confirmation_count=1,
            )
        self._beliefs[belief.record_id] = belief

    def retrieve(
        self,
        query: Any,
        top_k: int = 5,
        threshold: float = 0.0,
    ) -> list[MemoryRecord]:
        """检索元记忆.

        支持查询：
        - str: 按 record_id 查找信念
        - dict with "uncertain_only": True — 只返回高不确定性信念
        - dict with "unstable_only": True — 只返回不稳定信念
        """
        results: list[MemoryBelief] = []

        if isinstance(query, str):
            belief = self._beliefs.get(query)
            if belief:
                results = [belief]
        elif isinstance(query, dict):
            pool = list(self._beliefs.values())
            if query.get("uncertain_only"):
                pool = [b for b in pool if b.believed_accuracy < 0.5]
            if query.get("unstable_only"):
                pool = [b for b in pool if b.believed_stability < 0.3]
            # 按不确定性排序（越高越优先需要关注）
            pool.sort(key=lambda b: (1 - b.believed_accuracy) * (1 - b.believed_stability), reverse=True)
            results = pool[:top_k]

        return [
            MemoryRecord(
                record_id=b.record_id,
                memory_type=MemoryType.META,
                content=b,
                timestamp=b.last_confirmed or datetime.utcnow(),
                importance=b.believed_accuracy,
            )
            for b in results
        ]

    def forget(self, record_id: str) -> bool:
        """遗忘对某条记忆的认知."""
        if record_id in self._beliefs:
            del self._beliefs[record_id]
            self._forget_count += 1
            return True
        return False

    def consolidate(self) -> None:
        """巩固：应用遗忘曲线，更新信念稳定性."""
        now = datetime.utcnow()
        for belief in list(self._beliefs.values()):
            if belief.last_confirmed is None:
                continue
            elapsed = now - belief.last_confirmed
            # 指数衰减
            half_lives = elapsed.total_seconds() / self._decay_half_life.total_seconds()
            belief.believed_stability *= 0.5 ** half_lives

            # 若稳定性极低，标记为"可能已遗忘"
            if belief.believed_stability < 0.01:
                belief.believed_exists = False
                logger.debug("MetaMemory: %s marked as possibly forgotten", belief.record_id)

        self._consolidation_count += 1

    def get_stats(self) -> dict[str, Any]:
        total = len(self._beliefs)
        if total == 0:
            return {"total_beliefs": 0}

        exists = sum(1 for b in self._beliefs.values() if b.believed_exists)
        avg_acc = sum(b.believed_accuracy for b in self._beliefs.values()) / total
        avg_stab = sum(b.believed_stability for b in self._beliefs.values()) / total
        uncertain = sum(1 for b in self._beliefs.values() if b.believed_accuracy < 0.5)

        return {
            "total_beliefs": total,
            "believed_exists": exists,
            "believed_forgotten": total - exists,
            "avg_accuracy": avg_acc,
            "avg_stability": avg_stab,
            "uncertain_count": uncertain,
            "forget_count": self._forget_count,
            "consolidation_count": self._consolidation_count,
        }

    def confirm(self, record_id: str) -> None:
        """确认某条记忆仍然存在且准确（从检索成功中调用）."""
        belief = self._beliefs.get(record_id)
        if belief is None:
            return
        belief.confirmation_count += 1
        belief.last_confirmed = datetime.utcnow()
        belief.believed_stability = min(1.0, belief.believed_stability + 0.1)
        belief.believed_exists = True

    def contradict(self, record_id: str) -> None:
        """记录某条记忆被矛盾证据挑战."""
        belief = self._beliefs.get(record_id)
        if belief is None:
            return
        belief.contradiction_count += 1
        # 矛盾降低准确度和稳定性
        belief.believed_accuracy *= 0.9
        belief.believed_stability *= 0.8

    def estimate_recall_probability(self, record_id: str) -> float:
        """估计某条记忆的回忆概率.

        基于确认次数、矛盾次数、遗忘曲线.
        """
        belief = self._beliefs.get(record_id)
        if belief is None:
            return 0.0
        if not belief.believed_exists:
            return 0.0
        # 确认加分，矛盾减分
        score = belief.believed_accuracy * belief.believed_stability
        score *= (1.0 + 0.1 * belief.confirmation_count)
        score *= (0.9 ** belief.contradiction_count)
        return float(min(score, 1.0))

    def get_unknown_unknowns_hint(self) -> list[str]:
        """返回"未知未知"提示（盲区暗示）.

        找出信念数量极少的领域，暗示系统可能缺少相关记忆.
        """
        # 简化的启发式：若总信念数 < 10，全部视为盲区
        if len(self._beliefs) < 10:
            return ["记忆库整体稀疏，建议增加观测采样"]
        return []
