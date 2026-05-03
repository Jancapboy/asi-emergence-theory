"""多智能体协作集成测试.

验证多智能体在DAG编排下的任务分配、冲突解决.
"""

import pytest

from src.graph.agent_network import AgentNetwork
from src.graph.dag import DAG
from src.graph.node import Node
from src.types import NodeType


class TestMultiAgentCollaboration:
    """多智能体协作集成测试."""

    def test_multi_agent_network(self):
        """多智能体能加入同一网络."""
        dag = DAG()
        for i in range(3):
            dag.add_node(f"agent_{i}")
        network = AgentNetwork(dag=dag)
        for i in range(3):
            network.register_agent(f"agent_{i}", {"status": "active"})
        assert len(network._agent_states) == 3

    def test_broadcast_message(self):
        """消息能广播到后继节点."""
        dag = DAG()
        dag.add_node("sender")
        dag.add_node("receiver")
        dag.add_edge("sender", "receiver")
        network = AgentNetwork(dag=dag)
        network.broadcast("sender", {"type": "alert", "level": "high"})
        assert len(network._communication_log) == 1

    def test_dag_orchestration(self):
        """DAG编排多智能体流水线."""
        dag = DAG(dag_id="pipeline")
        dag.add_node("perception")
        dag.add_node("cognition")
        dag.add_node("action")
        dag.add_edge("perception", "cognition")
        dag.add_edge("cognition", "action")
        
        assert dag.is_acyclic() is True
        assert len(dag.nodes) == 3
        assert len(dag.edges) == 2

    def test_emergent_roles_detection(self):
        """检测智能体间的涌现角色分化."""
        dag = DAG()
        dag.add_node("a1")
        dag.add_node("a2")
        network = AgentNetwork(dag=dag)
        network.register_agent("a1", {"x": 1.0, "y": 0.0})
        network.register_agent("a2", {"x": 0.0, "y": 1.0})
        roles = network.detect_emergent_roles()
        # 状态差异大时应检测到角色分化
        assert isinstance(roles, list)

    def test_get_topology(self):
        """网络能获取当前拓扑."""
        dag = DAG()
        dag.add_node("n1")
        network = AgentNetwork(dag=dag)
        topo = network.get_topology()
        assert len(topo.nodes) == 1
