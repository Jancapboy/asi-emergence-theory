"""DAG 节点定义."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from src.types import NodeID, NodeType


@dataclass(slots=True)
class Node:
    """DAG 节点."""
    node_id: NodeID
    node_type: NodeType = NodeType.COGNITION
    parameters: dict[str, Any] = field(default_factory=dict)
    component_class: str = ""
    resource_requirements: dict[str, Any] = field(default_factory=dict)
