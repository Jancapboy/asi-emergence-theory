"""DAG 边定义."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from src.types import EdgeID, EdgeType, NodeID


@dataclass(slots=True)
class Edge:
    """DAG 边."""
    edge_id: EdgeID
    source: NodeID
    target: NodeID
    edge_type: EdgeType = EdgeType.DATA
    qos: dict[str, Any] = field(default_factory=dict)
