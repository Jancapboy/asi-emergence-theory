"""情景记忆.

存储时间序列事件（Observation），支持时间范围检索、情节回放与经验采样，
供 RecursiveImprover 复盘使用.

References:
    [PRD §3.1.4] 记忆层 - 情景记忆
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any

import numpy as np

from src.memory.base_memory import BaseMemory, MemoryRecord, MemoryType

logger = logging.getLogger(__name__)


@dataclass(slots=True)
class Episode:
    """情景片段.

    Attributes:
        episode_id: 唯一标识.
        start_time: 开始时间.
        end_time: 结束时间.
        events: 事件列表（按时间排序）.
        outcome: 结果评估（成功/失败/中性）.
        lessons: 提取的教训.
        tags: 标签.
    """
    episode_id: str
    start_time: datetime
    end_time: datetime
    events: list[dict[str, Any]] = field(default_factory=list)
    outcome: str = "neutral"  # success | failure | neutral
    lessons: list[str] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)


class EpisodicMemory(BaseMemory):
    """情景记忆.

    按时间顺序存储系统经历的事件序列，支持：
    - 时间范围检索：查询某段时间内的事件
    - 情节回放：按原始顺序重放事件
    - 经验采样：按结果过滤（只采失败案例用于复盘）
    """

    def __init__(self, max_capacity: int = 10000) -> None:
        self._episodes: list[Episode] = []
        self._events: list[dict[str, Any]] = []  # 扁平事件列表
        self._max_capacity = max_capacity
        self._forget_count = 0
        self._consolidation_count = 0
        logger.info("EpisodicMemory initialized: capacity=%d", max_capacity)

    def store(self, record: MemoryRecord) -> None:
        """存储事件到情景记忆.

        若 record.content 是 Episode，直接存储；否则包装为单事件 Episode.
        """
        if isinstance(record.content, Episode):
            episode = record.content
        else:
            episode = Episode(
                episode_id=record.record_id,
                start_time=record.timestamp,
                end_time=record.timestamp,
                events=[{"content": record.content, "time": record.timestamp.isoformat()}],
                tags=record.tags,
            )

        self._episodes.append(episode)
        self._events.append({
            "id": episode.episode_id,
            "time": episode.start_time,
            "content": episode.events,
            "outcome": episode.outcome,
        })

        # 容量检查
        if len(self._episodes) > self._max_capacity:
            self._evict_oldest()

    def retrieve(
        self,
        query: Any,
        top_k: int = 5,
        threshold: float = 0.0,
    ) -> list[MemoryRecord]:
        """检索情景记忆.

        支持查询类型：
        - dict with "time_range": (start, end) datetime tuple
        - dict with "outcome": "success" | "failure" | "neutral"
        - dict with "tags": [str]
        - str: 匹配 episode_id
        """
        results: list[Episode] = []

        if isinstance(query, dict):
            # 时间范围查询
            if "time_range" in query:
                start, end = query["time_range"]
                results = [
                    ep for ep in self._episodes
                    if start <= ep.start_time <= end or start <= ep.end_time <= end
                ]
            # 结果过滤
            elif "outcome" in query:
                target = query["outcome"]
                results = [ep for ep in self._episodes if ep.outcome == target]
            # 标签过滤
            elif "tags" in query:
                tags = set(query["tags"])
                results = [ep for ep in self._episodes if tags & set(ep.tags)]
        elif isinstance(query, str):
            # episode_id 精确匹配
            results = [ep for ep in self._episodes if ep.episode_id == query]

        # 按时间倒序
        results.sort(key=lambda ep: ep.start_time, reverse=True)
        results = results[:top_k]

        return [
            MemoryRecord(
                record_id=ep.episode_id,
                memory_type=MemoryType.EPISODIC,
                content=ep,
                timestamp=ep.start_time,
                importance=1.0 if ep.outcome == "failure" else 0.7,
                tags=ep.tags,
            )
            for ep in results
        ]

    def forget(self, record_id: str) -> bool:
        """遗忘指定情景."""
        for i, ep in enumerate(self._episodes):
            if ep.episode_id == record_id:
                self._episodes.pop(i)
                self._events = [e for e in self._events if e["id"] != record_id]
                self._forget_count += 1
                return True
        return False

    def consolidate(self) -> None:
        """巩固：合并相邻的短时事件，提取教训.

        简化的巩固策略：
        1. 合并 60 秒内相邻的 episode
        2. 从失败 episode 提取教训（用简单启发式）
        """
        if len(self._episodes) < 2:
            return

        merged: list[Episode] = []
        current = self._episodes[0]

        for ep in self._episodes[1:]:
            gap = (ep.start_time - current.end_time).total_seconds()
            if gap < 60 and current.outcome == ep.outcome:
                # 合并
                current.end_time = ep.end_time
                current.events.extend(ep.events)
                current.tags = list(set(current.tags) | set(ep.tags))
            else:
                # 提取教训
                if current.outcome == "failure" and not current.lessons:
                    current.lessons.append("未成功完成任务，需要复盘")
                merged.append(current)
                current = ep

        merged.append(current)
        self._episodes = merged
        self._consolidation_count += 1
        logger.info("EpisodicMemory consolidated: %d -> %d episodes", len(self._events), len(merged))

    def get_stats(self) -> dict[str, Any]:
        """获取统计信息."""
        outcomes = {"success": 0, "failure": 0, "neutral": 0}
        for ep in self._episodes:
            outcomes[ep.outcome] = outcomes.get(ep.outcome, 0) + 1

        return {
            "total_episodes": len(self._episodes),
            "total_events": len(self._events),
            "outcome_distribution": outcomes,
            "forget_count": self._forget_count,
            "consolidation_count": self._consolidation_count,
        }

    def replay(self, episode_id: str) -> Episode | None:
        """情节回放：返回指定 episode 的完整事件序列."""
        for ep in self._episodes:
            if ep.episode_id == episode_id:
                return ep
        return None

    def sample_experiences(self, outcome_filter: str | None = None, n: int = 5) -> list[Episode]:
        """经验采样：按结果过滤采样 episode.

        Args:
            outcome_filter: "success" | "failure" | "neutral" | None（全部）.
            n: 采样数量.

        Returns:
            List[Episode]: 采样结果.
        """
        pool = self._episodes
        if outcome_filter:
            pool = [ep for ep in pool if ep.outcome == outcome_filter]
        if not pool:
            return []
        indices = np.random.choice(len(pool), size=min(n, len(pool)), replace=False)
        return [pool[i] for i in indices]

    def _evict_oldest(self) -> None:
        """淘汰最旧记录."""
        if self._episodes:
            oldest = min(self._episodes, key=lambda ep: ep.start_time)
            self.forget(oldest.episode_id)
