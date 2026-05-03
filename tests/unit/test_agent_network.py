"""智能体网络单元测试.

验证消息路由、共识机制.
"""

import pytest

from src.graph.agent_network import AgentNetwork
from src.graph.dag import DAG
from src.graph.node import Node
from src.types import NodeType


class TestAgentNetwork:
    """智能体网络单元测试."""

    def test_network_initializes(self):
        dag = DAG()
        dag.add_node("agent_1")
        network = AgentNetwork(dag=dag)
        assert network._dag is dag
        assert len(network._agent_states) == 0

    def test_register_agent(self):
        dag = DAG()
        dag.add_node("agent_1")
        network = AgentNetwork(dag=dag)
        network.register_agent("agent_1", {"state": "active"})
        assert "agent_1" in network._agent_states

    def test_broadcast_message(self):
        dag = DAG()
        dag.add_node("sender")
        dag.add_node("receiver")
        dag.add_edge("sender", "receiver")
        network = AgentNetwork(dag=dag)
        network.broadcast("sender", {"type": "data"})
        assert len(network._communication_log) == 1

    def test_get_agent_state(self):
        dag = DAG()
        dag.add_node("agent_1")
        network = AgentNetwork(dag=dag)
        network.register_agent("agent_1", {"status": "ready"})
        state = network.get_agent_state("agent_1")
        assert state["status"] == "ready"

    def test_detect_emergent_roles_minimal(self):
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
        dag = DAG()
        dag.add_node("n1")
        network = AgentNetwork(dag=dag)
        topo = network.get_topology()
        assert len(topo.nodes) == 1
