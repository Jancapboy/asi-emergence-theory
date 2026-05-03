"""语义记忆.

存储概念、知识与关系图谱（类似向量知识库），
支持概念相似度检索与知识推理，供 MetaCognitiveMonitor 盲区分析使用.

References:
    [PRD §3.1.4] 记忆层 - 语义记忆
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

import numpy as np
from numpy.typing import NDArray

from src.memory.base_memory import BaseMemory, MemoryRecord, MemoryType

logger = logging.getLogger(__name__)
FloatArray = NDArray[np.float64]


@dataclass(slots=True)
class Concept:
    """概念节点.

    Attributes:
        concept_id: 概念标识.
        name: 概念名称.
        description: 描述.
        embedding: 语义向量.
        related_concepts: 关联概念 ID 列表.
        confidence: 置信度 [0, 1].
        source: 来源.
        timestamp: 创建时间.
    """
    concept_id: str
    name: str
    description: str
    embedding: FloatArray
    timestamp: datetime
    related_concepts: list[str] = field(default_factory=list)
    confidence: float = 1.0
    source: str = ""


@dataclass(slots=True)
class Relation:
    """概念关系.

    Attributes:
        relation_id: 关系标识.
        source_id: 源概念.
        target_id: 目标概念.
        relation_type: 关系类型（is_a, part_of, causes, enables, contradicts）.
        strength: 关系强度 [0, 1].
    """
    relation_id: str
    source_id: str
    target_id: str
    relation_type: str
    strength: float = 0.5


class SemanticMemory(BaseMemory):
    """语义记忆.

    维护概念图谱，支持：
    - 概念检索：基于语义向量相似度
    - 关系查询：查找概念间的关联路径
    - 知识推理：简单传递性推理
    """

    def __init__(self, embedding_dim: int = 32) -> None:
        self._concepts: dict[str, Concept] = {}
        self._relations: dict[str, Relation] = {}
        self._embedding_dim = embedding_dim
        self._forget_count = 0
        self._consolidation_count = 0
        logger.info("SemanticMemory initialized: dim=%d", embedding_dim)

    def store(self, record: MemoryRecord) -> None:
        """存储概念或关系到语义记忆.

        record.content 应为 Concept 或 Relation.
        """
        if isinstance(record.content, Concept):
            concept = record.content
            self._concepts[concept.concept_id] = concept
        elif isinstance(record.content, Relation):
            relation = record.content
            self._relations[relation.relation_id] = relation
        else:
            # 尝试将任意内容编码为概念
            concept = self._auto_concept(record)
            self._concepts[concept.concept_id] = concept

    def retrieve(
        self,
        query: Any,
        top_k: int = 5,
        threshold: float = 0.5,
    ) -> list[MemoryRecord]:
        """检索语义记忆.

        支持查询类型：
        - Concept: 按语义向量相似度检索相关概念
        - str: 按概念名称匹配
        - dict with "relation_path": (source, target) 查找关系路径
        """
        results: list[Concept] = []

        if isinstance(query, Concept):
            # 语义相似度检索
            similarities = []
            for concept in self._concepts.values():
                sim = self._cosine_similarity(query.embedding, concept.embedding)
                if sim >= threshold:
                    similarities.append((sim, concept))
            similarities.sort(key=lambda x: x[0], reverse=True)
            results = [c for _, c in similarities[:top_k]]
        elif isinstance(query, str):
            # 名称匹配
            query_lower = query.lower()
            for concept in self._concepts.values():
                if query_lower in concept.name.lower() or query_lower in concept.description.lower():
                    results.append(concept)
            results = results[:top_k]
        elif isinstance(query, dict) and "relation_path" in query:
            source, target = query["relation_path"]
            path = self._find_relation_path(source, target)
            # 将路径上的概念加入结果
            for node_id in path:
                if node_id in self._concepts:
                    results.append(self._concepts[node_id])

        return [
            MemoryRecord(
                record_id=c.concept_id,
                memory_type=MemoryType.SEMANTIC,
                content=c,
                timestamp=c.timestamp,
                importance=c.confidence,
                tags=c.related_concepts,
            )
            for c in results
        ]

    def forget(self, record_id: str) -> bool:
        """遗忘概念或关系."""
        if record_id in self._concepts:
            del self._concepts[record_id]
            # 清理相关关系
            self._relations = {
                rid: r for rid, r in self._relations.items()
                if r.source_id != record_id and r.target_id != record_id
            }
            self._forget_count += 1
            return True
        if record_id in self._relations:
            del self._relations[record_id]
            return True
        return False

    def consolidate(self) -> None:
        """巩固：合并相似概念，强化强关系，弱化弱关系.

        简化策略：
        1. 找到余弦相似度 > 0.9 的概念对，合并
        2. 删除强度 < 0.1 的关系
        """
        merged_ids: set[str] = set()
        new_concepts: dict[str, Concept] = {}

        for c1 in self._concepts.values():
            if c1.concept_id in merged_ids:
                continue
            for c2 in self._concepts.values():
                if c1.concept_id == c2.concept_id or c2.concept_id in merged_ids:
                    continue
                sim = self._cosine_similarity(c1.embedding, c2.embedding)
                if sim > 0.9:
                    # 合并 c2 到 c1
                    c1.related_concepts = list(set(c1.related_concepts + c2.related_concepts + [c2.concept_id]))
                    c1.confidence = max(c1.confidence, c2.confidence)
                    merged_ids.add(c2.concept_id)
            new_concepts[c1.concept_id] = c1

        # 清理弱关系
        self._relations = {
            rid: r for rid, r in self._relations.items()
            if r.strength >= 0.1 and r.source_id in new_concepts and r.target_id in new_concepts
        }
        self._concepts = new_concepts
        self._consolidation_count += 1
        logger.info("SemanticMemory consolidated: %d concepts, %d relations", len(self._concepts), len(self._relations))

    def get_stats(self) -> dict[str, Any]:
        return {
            "total_concepts": len(self._concepts),
            "total_relations": len(self._relations),
            "forget_count": self._forget_count,
            "consolidation_count": self._consolidation_count,
        }

    def _auto_concept(self, record: MemoryRecord) -> Concept:
        """从任意记录自动生成概念."""
        text = str(record.content)
        # 简单哈希作为 embedding
        import hashlib
        hash_val = int(hashlib.md5(text.encode()).hexdigest()[:16], 16)
        embedding = np.zeros(self._embedding_dim, dtype=np.float64)
        for i in range(self._embedding_dim):
            embedding[i] = ((hash_val >> (i * 2)) & 0xFF) / 255.0

        return Concept(
            concept_id=record.record_id,
            name=text[:50],
            description=text[:200],
            embedding=embedding,
            timestamp=record.timestamp,
        )

    @staticmethod
    def _cosine_similarity(a: FloatArray, b: FloatArray) -> float:
        """计算余弦相似度."""
        norm_a = np.linalg.norm(a)
        norm_b = np.linalg.norm(b)
        if norm_a == 0 or norm_b == 0:
            return 0.0
        return float(np.dot(a, b) / (norm_a * norm_b))

    def _find_relation_path(self, source: str, target: str) -> list[str]:
        """BFS 查找概念间的最短关系路径."""
        if source == target:
            return [source]
        if source not in self._concepts or target not in self._concepts:
            return []

        visited: set[str] = {source}
        queue: list[tuple[str, list[str]]] = [(source, [source])]

        while queue:
            current, path = queue.pop(0)
            # 查找当前节点的所有出边
            for relation in self._relations.values():
                if relation.source_id == current and relation.target_id not in visited:
                    new_path = path + [relation.target_id]
                    if relation.target_id == target:
                        return new_path
                    visited.add(relation.target_id)
                    queue.append((relation.target_id, new_path))

        return []
