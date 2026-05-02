"""蒙特卡洛树搜索（简化版）."""

from __future__ import annotations

import copy
import math
from typing import Any

import numpy as np

from src.graph.dag import DAG


class MCTSNode:
    """MCTS 节点."""

    def __init__(self, dag: DAG, parent: MCTSNode | None = None, action: str | None = None) -> None:
        self.dag = dag
        self.parent = parent
        self.action = action
        self.children: list[MCTSNode] = []
        self.visits = 0
        self.q_value = 0.0

    def is_terminal(self) -> bool:
        return len(self.dag.nodes) >= 10

    def is_fully_expanded(self) -> bool:
        return len(self.children) >= 3

    def best_child(self, c: float = 1.414) -> MCTSNode:
        if not self.children:
            return self
        scores = [
            child.q_value / (child.visits + 1e-12)
            + c * math.sqrt(math.log(self.visits + 1) / (child.visits + 1e-12))
            for child in self.children
        ]
        return self.children[int(np.argmax(scores))]


class MCTSTree:
    """MCTS 树."""

    def __init__(self, exploration_constant: float = 1.414, rollout_depth: int = 10) -> None:
        self.c = exploration_constant
        self.rollout_depth = rollout_depth

    def select(self, node: MCTSNode) -> MCTSNode:
        while not node.is_terminal() and node.is_fully_expanded():
            node = node.best_child(self.c)
        return node

    def expand(self, node: MCTSNode) -> MCTSNode:
        if node.is_terminal():
            return node
        action = f"add_node_{len(node.dag.nodes)}"
        new_dag = node.dag.clone()
        new_dag.add_node(f"node_{len(new_dag.nodes)}")
        child = MCTSNode(new_dag, parent=node, action=action)
        node.children.append(child)
        return child

    def simulate(self, node: MCTSNode, problem: str = "") -> float:
        """随机 rollout."""
        dag = node.dag.clone()
        for _ in range(self.rollout_depth):
            if len(dag.nodes) >= 10:
                break
            dag.add_node(f"roll_{np.random.randint(10000)}")
        return float(len(dag.nodes)) / 10.0

    def backpropagate(self, node: MCTSNode, reward: float) -> None:
        while node is not None:
            node.visits += 1
            node.q_value += reward
            node = node.parent
