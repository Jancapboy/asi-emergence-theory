"""智能体网络/DAG 实现."""

from __future__ import annotations

import logging
from typing import Any

import networkx as nx
import numpy as np

from src.config import get_config
from src.exceptions import InvalidDAGError, TopologyError
from src.graph.dag import DAG
from src.graph.edge import Edge
from src.graph.node import Node
from src.types import EdgeType, NodeID, NodeType

logger = logging.getLogger(__name__)


class AgentNetwork:
    """智能体网络.
    
    管理多个智能体的协作拓扑，支持涌现角色和涌现语言的检测.
    """

    def __init__(self, dag: DAG) -> None:
        """初始化智能体网络.
        
        Args:
            dag: 基础 DAG 拓扑.
        """
        self._dag = dag
        self._agent_states: dict[NodeID, dict[str, Any]] = {}
        self._communication_log: list[dict[str, Any]] = []
        self._config = get_config()
        logger.info("AgentNetwork initialized: %d nodes", len(dag))

    def register_agent(self, node_id: NodeID, initial_state: dict[str, Any]) -> None:
        """注册智能体.
        
        Args:
            node_id: 智能体对应的节点 ID.
            initial_state: 初始状态.
        
        Raises:
            ValueError: 如果节点不存在.
        """
        if node_id not in self._dag:
            raise ValueError(f"节点 {node_id} 不在 DAG 中")
        self._agent_states[node_id] = initial_state

    def broadcast(self, source: NodeID, message: dict[str, Any]) -> None:
        """广播消息到所有后继节点.
        
        Args:
            source: 源智能体.
            message: 消息内容.
        
        Raises:
            ValueError: 如果源节点不存在.
        """
        if source not in self._dag:
            raise ValueError(f"源节点 {source} 不存在")
        
        successors = self._dag.get_successors(source)
        for target in successors:
            self._communication_log.append({
                "source": source,
                "target": target,
                "message": message,
                "timestamp": __import__('datetime').datetime.utcnow().isoformat(),
            })

    def get_agent_state(self, node_id: NodeID) -> dict[str, Any]:
        """获取智能体状态.
        
        Args:
            node_id: 智能体节点 ID.
        
        Returns:
            Dict: 智能体状态.
        
        Raises:
            ValueError: 如果智能体未注册.
        """
        if node_id not in self._agent_states:
            raise ValueError(f"智能体 {node_id} 未注册")
        return self._agent_states[node_id].copy()

    def detect_emergent_roles(self) -> list[dict[str, Any]]:
        """检测涌现角色.
        
        通过分析智能体行为模式的分化程度，检测是否出现统计显著的角色分工.
        
        Returns:
            List[Dict]: 检测到的涌现角色列表.
        """
        # 简化实现：基于状态向量相似度聚类
        if len(self._agent_states) < 2:
            return []
        
        states = [
            np.array(list(state.values()), dtype=np.float64)
            for state in self._agent_states.values()
        ]
        
        # 计算状态向量两两相似度
        similarities = []
        for i in range(len(states)):
            for j in range(i + 1, len(states)):
                sim = np.dot(states[i], states[j]) / (
                    np.linalg.norm(states[i]) * np.linalg.norm(states[j]) + 1e-12
                )
                similarities.append(float(sim))
        
        # 若相似度方差大，说明存在角色分化
        if np.std(similarities) > 0.3:
            return [{"role": "differentiated", "confidence": float(np.std(similarities))}]
        
        return []

    def get_topology(self) -> DAG:
        """获取当前拓扑.
        
        Returns:
            DAG: 当前 DAG 的副本.
        """
        return self._dag.clone()
