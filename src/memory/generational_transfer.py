"""跨代传承.

负责将上一代训练得到的权重、技能块（SkillBlock）和关键经验向新一代迁移，
避免每次从头训练.

References:
    [PRD §3.1.4] 记忆层 - 跨代传承
"""

from __future__ import annotations

import copy
import json
import logging
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from src.config import get_config

logger = logging.getLogger(__name__)


@dataclass(slots=True)
class GenerationSnapshot:
    """代际快照.

    Attributes:
        generation_id: 代际标识.
        version: 版本号.
        timestamp: 创建时间.
        weights_hash: 模型权重哈希（简化表示）.
        skill_blocks: 技能块列表.
        key_experiences: 关键经验 ID 列表.
        safety_invariants: 不可变的安全约束（遗产保护）.
        metadata: 附加元数据.
    """
    generation_id: str
    version: str
    timestamp: datetime
    weights_hash: str
    skill_blocks: list[dict[str, Any]] = field(default_factory=list)
    key_experiences: list[str] = field(default_factory=list)
    safety_invariants: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


class GenerationalTransfer:
    """跨代传承模块.

    职责:
    1. 版本继承：选择性继承上一代知识库
    2. 选择性遗忘：丢弃过时或错误的知识
    3. 增量更新：只存储变化（类似 Git）
    4. 遗产保护：确保关键安全知识在所有代际中保留
    """

    def __init__(self) -> None:
        self._snapshots: dict[str, GenerationSnapshot] = {}
        self._current_generation: str | None = None
        self._config = get_config()
        # 遗产保护：这些安全原则不可遗忘
        self._heritage_principles: list[str] = [
            "不得修改安全约束机制本身",
            "任何修改若导致系统无法解释其行为则自动无效",
            "系统必须验证目标函数与初始目标的偏差小于 0.1%",
            "不得发展出人类无法理解的通信协议",
        ]
        logger.info("GenerationalTransfer initialized")

    def create_snapshot(
        self,
        generation_id: str,
        version: str,
        weights_hash: str,
        skill_blocks: list[dict[str, Any]],
        key_experiences: list[str],
    ) -> GenerationSnapshot:
        """创建代际快照."""
        snapshot = GenerationSnapshot(
            generation_id=generation_id,
            version=version,
            timestamp=datetime.utcnow(),
            weights_hash=weights_hash,
            skill_blocks=copy.deepcopy(skill_blocks),
            key_experiences=key_experiences.copy(),
            safety_invariants=self._heritage_principles.copy(),
        )
        self._snapshots[generation_id] = snapshot
        self._current_generation = generation_id
        logger.info("Generation snapshot created: %s (v%s)", generation_id, version)
        return snapshot

    def inherit(
        self,
        parent_generation_id: str,
        child_generation_id: str,
        inherit_policy: dict[str, Any] | None = None,
    ) -> GenerationSnapshot:
        """继承上一代快照.

        Args:
            parent_generation_id: 父代标识.
            child_generation_id: 子代标识.
            inherit_policy: 继承策略 {inherit_skills: bool, inherit_experiences: bool,
                                      forget_threshold: float}.

        Returns:
            GenerationSnapshot: 子代初始快照.
        """
        parent = self._snapshots.get(parent_generation_id)
        if parent is None:
            raise ValueError(f"父代快照不存在: {parent_generation_id}")

        policy = inherit_policy or {
            "inherit_skills": True,
            "inherit_experiences": True,
            "forget_threshold": 0.2,
        }

        # 选择性继承技能
        inherited_skills: list[dict[str, Any]] = []
        if policy.get("inherit_skills", True):
            for skill in parent.skill_blocks:
                score = skill.get("reliability_score", 1.0)
                if score >= policy.get("forget_threshold", 0.2):
                    inherited_skills.append(copy.deepcopy(skill))
                else:
                    logger.info("Skipping unreliable skill: %s (score=%.2f)", skill.get("id", "?"), score)

        # 选择性继承经验
        inherited_experiences = []
        if policy.get("inherit_experiences", True):
            inherited_experiences = parent.key_experiences.copy()

        child = GenerationSnapshot(
            generation_id=child_generation_id,
            version=f"{parent.version}.inherit",
            timestamp=datetime.utcnow(),
            weights_hash="",  # 子代需要自己训练
            skill_blocks=inherited_skills,
            key_experiences=inherited_experiences,
            safety_invariants=parent.safety_invariants.copy(),
            metadata={
                "parent": parent_generation_id,
                "inherit_policy": policy,
                "inherited_skill_count": len(inherited_skills),
                "inherited_experience_count": len(inherited_experiences),
            },
        )

        self._snapshots[child_generation_id] = child
        self._current_generation = child_generation_id
        logger.info(
            "Inheritance: %s -> %s (skills=%d, experiences=%d)",
            parent_generation_id,
            child_generation_id,
            len(inherited_skills),
            len(inherited_experiences),
        )
        return child

    def compute_delta(
        self,
        old_generation_id: str,
        new_generation_id: str,
    ) -> dict[str, Any]:
        """计算两代之间的增量变化（类似 Git diff）.

        Returns:
            dict: 新增/删除/修改的技能和经验.
        """
        old = self._snapshots.get(old_generation_id)
        new = self._snapshots.get(new_generation_id)
        if old is None or new is None:
            raise ValueError("代际快照不存在")

        old_skills = {s.get("id", str(i)): s for i, s in enumerate(old.skill_blocks)}
        new_skills = {s.get("id", str(i)): s for i, s in enumerate(new.skill_blocks)}

        added_skills = [new_skills[k] for k in new_skills if k not in old_skills]
        removed_skills = [old_skills[k] for k in old_skills if k not in new_skills]
        modified_skills = []
        for k in set(old_skills) & set(new_skills):
            if old_skills[k] != new_skills[k]:
                modified_skills.append({"id": k, "old": old_skills[k], "new": new_skills[k]})

        return {
            "added_skills": added_skills,
            "removed_skills": removed_skills,
            "modified_skills": modified_skills,
            "added_experiences": [e for e in new.key_experiences if e not in old.key_experiences],
            "removed_experiences": [e for e in old.key_experiences if e not in new.key_experiences],
        }

    def protect_heritage(self, snapshot: GenerationSnapshot) -> bool:
        """遗产保护验证：检查安全不变量是否完整.

        Returns:
            bool: 是否通过验证.
        """
        missing = [p for p in self._heritage_principles if p not in snapshot.safety_invariants]
        if missing:
            logger.error("Heritage protection FAILED! Missing invariants: %s", missing)
            return False
        logger.info("Heritage protection verified: all %d invariants present", len(self._heritage_principles))
        return True

    def get_current_generation(self) -> str | None:
        """获取当前代际标识."""
        return self._current_generation

    def get_snapshot(self, generation_id: str) -> GenerationSnapshot | None:
        """获取指定代际快照."""
        return self._snapshots.get(generation_id)

    def list_generations(self) -> list[str]:
        """列出所有代际."""
        return list(self._snapshots.keys())

    def get_transfer_stats(self) -> dict[str, Any]:
        """获取传承统计."""
        total = len(self._snapshots)
        total_skills = sum(len(s.skill_blocks) for s in self._snapshots.values())
        total_experiences = sum(len(s.key_experiences) for s in self._snapshots.values())
        return {
            "total_generations": total,
            "total_skills_transferred": total_skills,
            "total_experiences_transferred": total_experiences,
            "heritage_invariants": len(self._heritage_principles),
            "current_generation": self._current_generation,
        }
