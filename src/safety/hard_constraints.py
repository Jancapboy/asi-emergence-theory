"""硬停机条件."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable


@dataclass
class HardConstraint:
    """硬约束."""
    constraint_id: str
    name: str
    predicate: Callable[[dict[str, Any]], bool]
    violation_message: str
