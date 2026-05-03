"""DAG单元测试.

验证环检测、拓扑排序、节点/边增删.
"""

import pytest

from src.exceptions import InvalidDAGError

from src.graph.dag import DAG
from src.graph.node import Node
from src.graph.edge import Edge
from src.types import NodeType, EdgeType


class TestDAG:
    """DAG单元测试."""

    def test_dag_initializes(self):
        dag = DAG(dag_id="test")
        assert dag.dag_id == "test"
        assert len(dag.nodes) == 0
        assert len(dag.edges) == 0

    def test_add_node(self):
        dag = DAG()
        dag.add_node("n1", {"type": "cognition"})
        assert "n1" in dag.nodes
        assert dag.nodes["n1"].node_id == "n1"

    def test_add_edge(self):
        dag = DAG()
        dag.add_node("n1")
        dag.add_node("n2")
        dag.add_edge("n1", "n2")
        assert len(dag.edges) == 1
        assert dag.edges[0].source == "n1"
        assert dag.edges[0].target == "n2"

    def test_add_edge_missing_node_raises(self):
        dag = DAG()
        with pytest.raises(ValueError):
            dag.add_edge("n1", "n2")

    def test_is_acyclic_true(self):
        dag = DAG()
        dag.add_node("n1")
        dag.add_node("n2")
        dag.add_node("n3")
        dag.add_edge("n1", "n2")
        dag.add_edge("n2", "n3")
        assert dag.is_acyclic() is True

    def test_dag_add_cycle_raises(self):
        """DAG添加环时应抛出异常."""
        dag = DAG()
        dag.add_node("n1")
        dag.add_node("n2")
        dag.add_node("n3")
        dag.add_edge("n1", "n2")
        dag.add_edge("n2", "n3")
        with pytest.raises(InvalidDAGError):
            dag.add_edge("n3", "n1")  # 形成环，应抛出异常

    def test_has_edge(self):
        dag = DAG()
        dag.add_node("n1")
        dag.add_node("n2")
        dag.add_edge("n1", "n2")
        assert dag.has_edge("n1", "n2") is True
        assert dag.has_edge("n2", "n1") is False

    def test_empty_dag_is_acyclic(self):
        dag = DAG()
        assert dag.is_acyclic() is True

    def test_single_node_no_edges(self):
        dag = DAG()
        dag.add_node("n1")
        assert dag.is_acyclic() is True
        assert len(dag.edges) == 0
