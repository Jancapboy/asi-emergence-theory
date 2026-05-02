"""有向无环图（DAG）."""

from __future__ import annotations

import logging
from typing import Any

import networkx as nx

from src.exceptions import InvalidDAGError
from src.graph.edge import Edge
from src.graph.node import Node
from src.types import EdgeType, NodeID

logger = logging.getLogger(__name__)


class DAG:
    """有向无环图."""

    def __init__(self, dag_id: str | None = None) -> None:
        import uuid
        self.dag_id = dag_id or str(uuid.uuid4())
        self._graph = nx.DiGraph()
        self.nodes: dict[NodeID, Node] = {}
        self.edges: list[Edge] = []
        logger.info("DAG initialized: %s", self.dag_id)

    def add_node(self, node_id: NodeID, parameters: dict[str, Any] | None = None) -> None:
        if not node_id:
            raise ValueError("node_id cannot be empty")
        node = Node(node_id=node_id, parameters=parameters or {})
        self.nodes[node_id] = node
        self._graph.add_node(node_id)

    def add_edge(self, source: NodeID, target: NodeID, edge_type: EdgeType = EdgeType.DATA) -> None:
        if source not in self.nodes:
            raise ValueError(f"Source node {source} does not exist")
        if target not in self.nodes:
            raise ValueError(f"Target node {target} does not exist")
        self._graph.add_edge(source, target)
        if not nx.is_directed_acyclic_graph(self._graph):
            self._graph.remove_edge(source, target)
            raise InvalidDAGError(f"Adding edge {source}->{target} creates a cycle")
        edge = Edge(
            edge_id=f"{source}-{target}-{edge_type.name}",
            source=source,
            target=target,
            edge_type=edge_type,
        )
        self.edges.append(edge)

    def remove_node(self, node_id: NodeID) -> None:
        if node_id not in self.nodes:
            raise ValueError(f"Node {node_id} does not exist")
        del self.nodes[node_id]
        self._graph.remove_node(node_id)
        self.edges = [e for e in self.edges if e.source != node_id and e.target != node_id]

    def is_acyclic(self) -> bool:
        return nx.is_directed_acyclic_graph(self._graph)

    def topological_sort(self) -> list[NodeID]:
        try:
            return list(nx.topological_sort(self._graph))
        except nx.NetworkXUnfeasible as exc:
            raise InvalidDAGError("DAG has a cycle") from exc

    def get_predecessors(self, node_id: NodeID) -> list[NodeID]:
        return list(self._graph.predecessors(node_id))

    def get_successors(self, node_id: NodeID) -> list[NodeID]:
        return list(self._graph.successors(node_id))

    def has_edge(self, source: NodeID, target: NodeID) -> bool:
        return self._graph.has_edge(source, target)

    def clone(self) -> DAG:
        new_dag = DAG()
        for node_id, node in self.nodes.items():
            new_dag.add_node(node_id, node.parameters.copy())
        for edge in self.edges:
            new_dag.add_edge(edge.source, edge.target, edge.edge_type)
        return new_dag

    def to_dict(self) -> dict[str, Any]:
        return {
            "dag_id": self.dag_id,
            "nodes": [
                {
                    "node_id": n.node_id,
                    "node_type": n.node_type.name,
                    "parameters": n.parameters,
                    "component_class": n.component_class,
                }
                for n in self.nodes.values()
            ],
            "edges": [
                {
                    "edge_id": e.edge_id,
                    "source": e.source,
                    "target": e.target,
                    "edge_type": e.edge_type.name,
                }
                for e in self.edges
            ],
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> DAG:
        from src.types import EdgeType, NodeType
        dag = cls(dag_id=data.get("dag_id"))
        for node_data in data.get("nodes", []):
            node_type = NodeType[node_data.get("node_type", "COGNITION")]
            node = Node(
                node_id=node_data["node_id"],
                node_type=node_type,
                parameters=node_data.get("parameters", {}),
                component_class=node_data.get("component_class", ""),
            )
            dag.nodes[node.node_id] = node
            dag._graph.add_node(node.node_id)
        for edge_data in data.get("edges", []):
            edge_type = EdgeType[edge_data.get("edge_type", "DATA")]
            dag.add_edge(edge_data["source"], edge_data["target"], edge_type)
        return dag

    def __len__(self) -> int:
        return len(self.nodes)

    def __contains__(self, node_id: NodeID) -> bool:
        return node_id in self.nodes
