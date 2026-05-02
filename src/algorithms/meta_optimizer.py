"""元优化器（协调 GA/MCTS/BO）."""

from __future__ import annotations

from typing import Any

from src.graph.dag import DAG
from src.types import SafetyConstraint


class MetaOptimizer:
    """元优化器."""

    def select_strategy(
        self,
        current_dag: DAG,
        performance_target: Any,
        search_budget: Any,
    ) -> str:
        """选择搜索策略."""
        n_nodes = len(current_dag.nodes)
        if n_nodes < 5:
            return "hybrid"
        if n_nodes < 10:
            return "ga"
        return "bo"


class DAGValidator:
    """DAG 验证器."""

    def validate(self, dag: DAG) -> bool:
        """验证 DAG 合法性."""
        return dag.is_acyclic()
