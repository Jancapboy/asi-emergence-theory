"""程序记忆（SkillBlock）."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class SkillBlock:
    """技能块."""
    skill_id: str
    name: str
    code: str
    parameters: dict[str, Any]


class ProceduralMemory:
    """程序记忆."""

    def __init__(self) -> None:
        self._skills: dict[str, SkillBlock] = {}

    def store(self, skill: SkillBlock) -> None:
        self._skills[skill.skill_id] = skill

    def retrieve(self, skill_id: str) -> SkillBlock | None:
        return self._skills.get(skill_id)
