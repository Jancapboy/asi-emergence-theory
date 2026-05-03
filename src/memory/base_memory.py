"""记忆抽象基类.

定义所有记忆类型的统一接口（存储/检索/遗忘/巩固），
供情景记忆、语义记忆、程序记忆、元记忆继承。

References:
    [PRD §3.1.4] 记忆层 - 记忆类型
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
from typing import Any, Protocol

logger = logging.getLogger(__name__)


class MemoryType(Enum):
    """记忆类型."""
    EPISODIC = auto()     # 情景记忆
    SEMANTIC = auto()     # 语义记忆
    PROCEDURAL = auto()   # 程序记忆
    META = auto()         # 元记忆
    WORKING = auto()      # 工作记忆


@dataclass(slots=True)
class MemoryRecord:
    """记忆记录.

    Attributes:
        record_id: 唯一标识.
        memory_type: 记忆类型.
        content: 记忆内容.
        timestamp: 创建时间.
        importance: 重要性评分 [0, 1].
        access_count: 被访问次数.
        last_accessed: 最后访问时间.
        tags: 标签列表.
        source: 来源标识.
    """
    record_id: str
    memory_type: MemoryType
    content: Any
    timestamp: datetime
    importance: float = 0.5
    access_count: int = 0
    last_accessed: datetime | None = None
    tags: list[str] = field(default_factory=list)
    source: str = ""


class BaseMemory(Protocol):
    """记忆抽象协议.

    所有具体记忆实现必须遵循此协议.
    """

    def store(self, record: MemoryRecord) -> None:
        """存储记忆记录."""
        ...

    def retrieve(
        self,
        query: Any,
        top_k: int = 5,
        threshold: float = 0.0,
    ) -> list[MemoryRecord]:
        """检索记忆.

        Args:
            query: 查询条件.
            top_k: 返回最大数量.
            threshold: 相似度阈值.

        Returns:
            List[MemoryRecord]: 匹配的记忆记录.
        """
        ...

    def forget(self, record_id: str) -> bool:
        """遗忘指定记录.

        Returns:
            bool: 是否成功遗忘.
        """
        ...

    def consolidate(self) -> None:
        """巩固记忆（压缩、泛化、去重）."""
        ...

    def get_stats(self) -> dict[str, Any]:
        """获取记忆统计信息."""
        ...


@dataclass(slots=True)
class MemoryStats:
    """记忆层统计.

    Attributes:
        total_records: 总记录数.
        by_type: 按类型统计.
        total_size_bytes: 估计总大小（字节）.
        avg_importance: 平均重要性.
        forget_count: 遗忘计数.
        consolidation_count: 巩固计数.
    """
    total_records: int
    by_type: dict[str, int]
    total_size_bytes: int
    avg_importance: float
    forget_count: int
    consolidation_count: int


class MemoryManager:
    """记忆管理器.

    统一管理所有记忆类型，负责：
    1. 记忆路由（按类型分发到对应存储）
    2. 跨记忆检索（全局搜索）
    3. 遗忘策略（基于重要性、访问频率、时间衰减）
    4. 巩固调度（定期压缩与泛化）
    """

    def __init__(self) -> None:
        self._memories: dict[MemoryType, BaseMemory] = {}
        self._global_index: dict[str, MemoryRecord] = {}
        self._forget_threshold = 0.1  # 重要性低于此值可被遗忘
        self._decay_rate = 0.01        # 每秒衰减率
        logger.info("MemoryManager initialized")

    def register(self, memory_type: MemoryType, memory: BaseMemory) -> None:
        """注册记忆实例."""
        self._memories[memory_type] = memory
        logger.info("Registered memory: %s", memory_type.name)

    def store(self, record: MemoryRecord) -> None:
        """全局存储：路由到对应记忆类型."""
        memory = self._memories.get(record.memory_type)
        if memory is not None:
            memory.store(record)
            self._global_index[record.record_id] = record
        else:
            logger.warning("No memory backend for type: %s", record.memory_type.name)

    def retrieve(
        self,
        query: Any,
        memory_type: MemoryType | None = None,
        top_k: int = 5,
        threshold: float = 0.0,
    ) -> list[MemoryRecord]:
        """全局检索.

        若指定 memory_type，只在对应记忆中检索；否则跨所有记忆检索.
        """
        results: list[MemoryRecord] = []
        targets = [memory_type] if memory_type else list(self._memories.keys())

        for mt in targets:
            memory = self._memories.get(mt)
            if memory is not None:
                try:
                    results.extend(memory.retrieve(query, top_k, threshold))
                except Exception as exc:
                    logger.warning("Memory retrieval failed for %s: %s", mt.name, exc)

        # 按重要性排序
        results.sort(key=lambda r: r.importance, reverse=True)
        return results[:top_k]

    def forget(self, record_id: str) -> bool:
        """全局遗忘."""
        record = self._global_index.pop(record_id, None)
        if record is None:
            return False
        memory = self._memories.get(record.memory_type)
        if memory is not None:
            return memory.forget(record_id)
        return False

    def apply_decay(self) -> None:
        """应用时间衰减到所有记忆的重要性."""
        import time
        now = datetime.utcnow()
        for record in self._global_index.values():
            elapsed = (now - record.timestamp).total_seconds()
            record.importance *= (1.0 - self._decay_rate) ** elapsed

    def selective_forget(self, capacity_limit: int) -> int:
        """选择性遗忘：当总记录数超过容量限制时，遗忘低重要性记录.

        Returns:
            int: 遗忘的记录数.
        """
        if len(self._global_index) <= capacity_limit:
            return 0

        # 按重要性+访问频率排序，删除末尾
        sorted_records = sorted(
            self._global_index.values(),
            key=lambda r: (r.importance, r.access_count),
        )
        to_forget = sorted_records[: len(self._global_index) - capacity_limit]
        count = 0
        for record in to_forget:
            if record.importance < self._forget_threshold:
                if self.forget(record.record_id):
                    count += 1
        logger.info("Selective forget: %d records removed (threshold=%.2f)", count, self._forget_threshold)
        return count

    def consolidate_all(self) -> None:
        """触发所有记忆的巩固."""
        for memory in self._memories.values():
            try:
                memory.consolidate()
            except Exception as exc:
                logger.warning("Consolidation failed: %s", exc)

    def get_stats(self) -> MemoryStats:
        """获取全局记忆统计."""
        total = len(self._global_index)
        by_type: dict[str, int] = {}
        for record in self._global_index.values():
            key = record.memory_type.name
            by_type[key] = by_type.get(key, 0) + 1

        total_size = sum(len(str(r.content).encode()) for r in self._global_index.values())
        avg_imp = sum(r.importance for r in self._global_index.values()) / max(total, 1)

        return MemoryStats(
            total_records=total,
            by_type=by_type,
            total_size_bytes=total_size,
            avg_importance=avg_imp,
            forget_count=0,  # TODO: track
            consolidation_count=0,
        )
