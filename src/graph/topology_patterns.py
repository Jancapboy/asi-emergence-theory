"""涌现拓扑模式库."""

from __future__ import annotations

from src.graph.dag import DAG


def create_star_topology(center: str, leaves: list[str]) -> DAG:
    """星型拓扑."""
    dag = DAG()
    dag.add_node(center)
    for leaf in leaves:
        dag.add_node(leaf)
        dag.add_edge(center, leaf)
    return dag


def create_chain_topology(nodes: list[str]) -> DAG:
    """链式拓扑."""
    dag = DAG()
    for n in nodes:
        dag.add_node(n)
    for i in range(len(nodes) - 1):
        dag.add_edge(nodes[i], nodes[i + 1])
    return dag
