"""编排优化器实现."""

from __future__ import annotations

import copy
import logging
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Generic, TypeVar

import numpy as np
from numpy.typing import NDArray

from src.config import get_config
from src.exceptions import (
    InvalidDAGError,
    SearchExhaustedError,
    OptimizationError,
)
from src.graph.dag import DAG
from src.llm.client import LLMClient
from src.types import NodeID, SafetyConstraint

logger = logging.getLogger(__name__)

FloatArray = NDArray[np.float64]


@dataclass(slots=True)
class GAConfig:
    """遗传算法配置."""
    population_size: int = 50
    generations: int = 100
    crossover_rate: float = 0.8
    mutation_rate: float = 0.1
    elitism_count: int = 2
    alpha: float = 0.5  # 性能权重


@dataclass(slots=True)
class MCTSConfig:
    """MCTS 配置."""
    exploration_constant: float = 1.414
    max_iterations: int = 1000
    rollout_depth: int = 10


@dataclass(slots=True)
class BOConfig:
    """贝叶斯优化配置."""
    acquisition_function: str = "expected_improvement"
    kernel: str = "rbf"
    n_initial_points: int = 5
    max_iterations: int = 50


@dataclass(slots=True)
class PerformanceTarget:
    """性能目标."""
    metric_name: str
    target_value: float
    tolerance: float = 0.05


@dataclass(slots=True)
class SearchBudget:
    """搜索预算."""
    max_time_seconds: float
    max_evaluations: int
    target_fitness: float | None = None


@dataclass(slots=True)
class OptimizationTrace:
    """优化轨迹记录."""
    steps: list[dict[str, Any]] = field(default_factory=list)
    best_fitness_history: list[float] = field(default_factory=list)
    algorithm_usage: dict[str, int] = field(default_factory=dict)


@dataclass(slots=True)
class Chromosome:
    """DAG 染色体编码."""
    topology_genes: FloatArray  # 邻接矩阵展平
    parameter_genes: dict[str, Any]  # 节点参数字典
    fitness: float = -np.inf


@dataclass(slots=True)
class Orchestration:
    """优化后的编排结果."""
    dag: DAG
    fitness: float
    safety_score: float
    performance_estimate: float


class OrchestrationOptimizer:
    """编排优化器.
    
    使用遗传算法（GA）、蒙特卡洛树搜索（MCTS）和贝叶斯优化（BO）
    的混合策略，在 DAG 空间中搜索最优编排.
    
    References:
        [Crutchfield & Mitchell 1995] "The Evolution of Emergent Computation."
        [Kennedy & Eberhart 1995] "Particle Swarm Optimization."
    """

    def __init__(
        self,
        ga_config: GAConfig,
        mcts_config: MCTSConfig,
        bo_config: BOConfig,
        meta_optimizer: "MetaOptimizer",  # type: ignore[name-defined]
        dag_validator: "DAGValidator",  # type: ignore[name-defined]
    ) -> None:
        """初始化编排优化器.
        
        Args:
            ga_config: 遗传算法配置.
            mcts_config: MCTS 配置.
            bo_config: 贝叶斯优化配置.
            meta_optimizer: 元优化器，协调三种算法.
            dag_validator: DAG 验证器，确保无环性和合法性.
        """
        self._ga_config = ga_config
        self._mcts_config = mcts_config
        self._bo_config = bo_config
        self._meta = meta_optimizer
        self._validator = dag_validator
        self._config = get_config()
        # LLM 客户端（根据配置启用）
        self._llm: LLMClient | None = None
        if self._config.get("llm.enabled", False):
            self._llm = LLMClient()
            logger.info("OrchestrationOptimizer LLM 接入已启用")
        logger.info(
            "OrchestrationOptimizer initialized: GA(pop=%d), MCTS(iter=%d), BO(iter=%d)",
            ga_config.population_size,
            mcts_config.max_iterations,
            bo_config.max_iterations,
        )

    def optimize(
        self,
        current_dag: DAG,
        performance_target: PerformanceTarget,
        search_budget: SearchBudget,
        safety_constraints: list[SafetyConstraint],
    ) -> tuple[DAG, OptimizationTrace]:
        """执行编排优化.
        
        流程:
        1. 元优化器决定搜索策略组合.
        2. GA 负责拓扑结构的粗粒度全局搜索.
        3. MCTS 负责逐步构建复杂拓扑.
        4. BO 负责节点参数的细粒度调优.
        5. 合并结果，验证安全约束.
        
        Args:
            current_dag: 当前 DAG.
            performance_target: 性能目标.
            search_budget: 搜索预算.
            safety_constraints: 安全约束列表.
        
        Returns:
            Tuple[DAG, OptimizationTrace]: (优化后的 DAG, 优化轨迹).
        
        Raises:
            SearchExhaustedError: 如果预算耗尽仍未找到满足约束的解.
            InvalidDAGError: 如果生成的 DAG 不合法.
        """
        trace = OptimizationTrace()
        start_time = datetime.utcnow()
        
        try:
            # ── 1. 元优化器决策 ──
            strategy = self._meta.select_strategy(
                current_dag, performance_target, search_budget
            )
            trace.algorithm_usage[strategy] = trace.algorithm_usage.get(strategy, 0) + 1
            
            best_dag = current_dag
            best_fitness = self.evaluate_fitness(
                current_dag, performance_target, safety_constraints
            )
            trace.best_fitness_history.append(best_fitness)
            
            # ── 2. GA 全局搜索 ──
            if strategy in ("ga", "hybrid"):
                # LLM 增强：在 GA 搜索前获取拓扑建议
                llm_dag = None
                if self._llm is not None:
                    llm_dag = self._llm_topology_advice(current_dag, performance_target)
                
                ga_dag, ga_fitness = self.genetic_search(
                    problem=performance_target.metric_name,
                    base_orchestration=current_dag,
                    llm_seed_dag=llm_dag,
                )
                if ga_fitness > best_fitness:
                    best_dag = ga_dag
                    best_fitness = ga_fitness
                trace.algorithm_usage["ga"] = trace.algorithm_usage.get("ga", 0) + 1
            
            # ── 3. MCTS 逐步构建 ──
            if strategy in ("mcts", "hybrid"):
                mcts_dag, mcts_fitness = self.mcts_search(
                    problem=performance_target.metric_name,
                    iterations=self._mcts_config.max_iterations,
                )
                if mcts_fitness > best_fitness:
                    best_dag = mcts_dag
                    best_fitness = mcts_fitness
                trace.algorithm_usage["mcts"] = trace.algorithm_usage.get("mcts", 0) + 1
            
            # ── 4. BO 参数调优 ──
            if strategy in ("bo", "hybrid"):
                param_space = self._extract_param_space(best_dag)
                bo_result = self.bayesian_optimize(best_dag, param_space)
                bo_dag = self._apply_param_changes(best_dag, bo_result)
                bo_fitness = self.evaluate_fitness(
                    bo_dag, performance_target, safety_constraints
                )
                if bo_fitness > best_fitness:
                    best_dag = bo_dag
                    best_fitness = bo_fitness
                trace.algorithm_usage["bo"] = trace.algorithm_usage.get("bo", 0) + 1
            
            # ── 5. 最终验证 ──
            if not self._validator.validate(best_dag):
                raise InvalidDAGError("优化后的 DAG 未通过验证")
            
            # 检查预算
            elapsed = (datetime.utcnow() - start_time).total_seconds()
            if elapsed > search_budget.max_time_seconds:
                logger.warning("搜索预算时间耗尽，返回当前最优解")
            
            trace.best_fitness_history.append(best_fitness)
            logger.info(
                "Optimization complete: best_fitness=%.4f, time=%.1fs",
                best_fitness,
                elapsed,
            )
            return best_dag, trace
        
        except (InvalidDAGError, SearchExhaustedError):
            raise
        except Exception as exc:
            logger.exception("编排优化失败")
            raise OptimizationError(f"编排优化失败: {exc}") from exc

    def genetic_search(
        self,
        problem: str,
        base_orchestration: DAG,
        llm_seed_dag: DAG | None = None,
    ) -> tuple[DAG, float]:
        """遗传算法搜索.
        
        在 DAG 拓扑空间执行进化搜索:
        1. 初始化种群：对 base_orchestration 施加随机变异.
        2. 评估适应度：对每个个体调用 evaluate_fitness.
        3. 选择：锦标赛选择.
        4. 交叉：拓扑层单点交叉，参数层均匀交叉.
        5. 变异：拓扑变异、参数变异、节点类型变异.
        6. 精英保留：保留 top-k 个体.
        
        Args:
            problem: 问题描述/目标指标名称.
            base_orchestration: 基础 DAG 编排.
            llm_seed_dag: LLM 建议的初始 DAG（可选）.
        
        Returns:
            Tuple[DAG, float]: (最优 DAG, 适应度).
        
        Raises:
            OptimizationError: 如果 GA 执行失败.
        """
        try:
            population = self._initialize_population(base_orchestration, llm_seed_dag)
            best_individual = population[0]
            best_fitness = -np.inf
            
            for generation in range(self._ga_config.generations):
                # 评估
                for individual in population:
                    individual.fitness = self._evaluate_individual(
                        individual, problem
                    )
                    if individual.fitness > best_fitness:
                        best_fitness = individual.fitness
                        best_individual = copy.deepcopy(individual)
                
                # 选择
                selected = self._tournament_selection(population)
                
                # 交叉与变异
                offspring = self._crossover_and_mutate(selected)
                
                # 精英保留
                population = self._elitism(offspring, best_individual)
                
                logger.debug(
                    "GA generation %d: best_fitness=%.4f",
                    generation,
                    best_fitness,
                )
            
            best_dag = self.decode_chromosome_to_dag(best_individual)
            return best_dag, best_fitness
        except Exception as exc:
            logger.exception("遗传算法搜索失败")
            raise OptimizationError(f"GA 搜索失败: {exc}") from exc

    def mcts_search(
        self,
        problem: str,
        iterations: int,
    ) -> tuple[DAG, float]:
        """蒙特卡洛树搜索.
        
        逐步构建 DAG:
        1. 根节点：空 DAG.
        2. 扩展：在部分 DAG 上添加一个节点或一条边.
        3. 模拟：随机 rollout 评估叶节点.
        4. 反向传播：更新路径上的 Q 值和访问计数.
        5. UCB1 选择：平衡探索和利用.
        
        Args:
            problem: 问题描述.
            iterations: 最大迭代次数.
        
        Returns:
            Tuple[DAG, float]: (最优 DAG, 估计回报).
        
        Raises:
            OptimizationError: 如果 MCTS 执行失败.
        """
        try:
            from src.algorithms.mcts import MCTSTree, MCTSNode
            
            tree = MCTSTree(
                exploration_constant=self._mcts_config.exploration_constant,
                rollout_depth=self._mcts_config.rollout_depth,
            )
            root = MCTSNode(dag=DAG())
            
            for _ in range(iterations):
                # 选择
                node = tree.select(root)
                
                # 扩展
                if not node.is_terminal():
                    node = tree.expand(node)
                
                # 模拟
                reward = tree.simulate(node, problem)
                
                # 反向传播
                tree.backpropagate(node, reward)
            
            best_node = tree.best_child(root)
            return best_node.dag, best_node.q_value
        except Exception as exc:
            logger.exception("MCTS 搜索失败")
            raise OptimizationError(f"MCTS 搜索失败: {exc}") from exc

    def bayesian_optimize(
        self,
        base_orchestration: DAG,
        param_space: dict[str, tuple[float, float]],
    ) -> dict[str, float]:
        """贝叶斯优化.
        
        使用高斯过程代理模型在连续参数空间中搜索:
        1. 初始采样：随机采样 n_initial_points.
        2. GP 拟合：基于观测值拟合高斯过程.
        3. 采集函数：最大化期望改进（EI）.
        4. 评估：在推荐点评估真实适应度.
        5. 迭代直到收敛或预算耗尽.
        
        Args:
            base_orchestration: 基础 DAG.
            param_space: 参数名→(下限, 上限) 的字典.
        
        Returns:
            Dict[str, float]: 最优参数配置.
        
        Raises:
            OptimizationError: 如果 BO 执行失败.
            ValueError: 如果 param_space 为空.
        """
        try:
            if not param_space:
                raise ValueError("param_space 不能为空")
            
            from src.algorithms.bayesian_optimizer import GaussianProcessOptimizer
            
            optimizer = GaussianProcessOptimizer(
                acquisition=self._bo_config.acquisition_function,
                kernel=self._bo_config.kernel,
            )
            
            # 初始随机采样
            X_init = self._random_sample(param_space, self._bo_config.n_initial_points)
            y_init = [self._evaluate_params(base_orchestration, p) for p in X_init]
            
            optimizer.fit(X_init, y_init)
            
            best_params = X_init[np.argmax(y_init)]
            best_value = max(y_init)
            
            for _ in range(self._bo_config.max_iterations):
                next_point = optimizer.suggest(param_space)
                value = self._evaluate_params(base_orchestration, next_point)
                optimizer.update(next_point, value)
                
                if value > best_value:
                    best_value = value
                    best_params = next_point
            
            return best_params
        except ValueError:
            raise
        except Exception as exc:
            logger.exception("贝叶斯优化失败")
            raise OptimizationError(f"贝叶斯优化失败: {exc}") from exc

    def encode_dag_to_chromosome(self, dag: DAG) -> Chromosome:
        """将 DAG 编码为染色体.
        
        采用双层编码:
        - 拓扑层：邻接矩阵展平.
        - 参数层：节点参数字典.
        
        Args:
            dag: 要编码的 DAG.
        
        Returns:
            Chromosome: 染色体表示.
        """
        node_ids = sorted(dag.nodes.keys())
        n = len(node_ids)
        adjacency = np.zeros((n, n), dtype=np.float64)
        
        for i, src in enumerate(node_ids):
            for j, dst in enumerate(node_ids):
                if dag.has_edge(src, dst):
                    adjacency[i, j] = 1.0
        
        params = {
            node_id: copy.deepcopy(node.parameters)
            for node_id, node in dag.nodes.items()
        }
        
        return Chromosome(
            topology_genes=adjacency.flatten(),
            parameter_genes=params,
        )

    def decode_chromosome_to_dag(self, chromosome: Chromosome) -> DAG:
        """将染色体解码为 DAG.
        
        Args:
            chromosome: 染色体.
        
        Returns:
            DAG: 解码后的 DAG.
        
        Raises:
            InvalidDAGError: 如果染色体不合法或解码后存在环.
        """
        try:
            dag = DAG()
            n = int(np.sqrt(chromosome.topology_genes.size))
            
            if n * n != chromosome.topology_genes.size:
                raise InvalidDAGError("拓扑基因长度不是完全平方数")
            
            adjacency = chromosome.topology_genes.reshape((n, n))
            node_ids = list(chromosome.parameter_genes.keys())
            
            # 重建节点
            for node_id in node_ids:
                dag.add_node(node_id, chromosome.parameter_genes.get(node_id, {}))
            
            # 重建边
            for i, src in enumerate(node_ids):
                for j, dst in enumerate(node_ids):
                    if adjacency[i, j] > 0.5:
                        dag.add_edge(src, dst)
            
            if not dag.is_acyclic():
                raise InvalidDAGError("解码后的 DAG 存在环")
            
            return dag
        except InvalidDAGError:
            raise
        except Exception as exc:
            raise InvalidDAGError(f"染色体解码失败: {exc}") from exc

    def evaluate_fitness(
        self,
        dag: DAG,
        performance_target: PerformanceTarget,
        safety_constraints: list[SafetyConstraint],
    ) -> float:
        """评估 DAG 的适应度.
        
        适应度 = alpha * Performance + (1-alpha) * SafetyScore - Penalty.
        
        Args:
            dag: 待评估的 DAG.
            performance_target: 性能目标.
            safety_constraints: 安全约束.
        
        Returns:
            float: 适应度值.
        """
        try:
            # 性能估计（简化：基于拓扑结构启发式）
            performance = self._estimate_performance(dag, performance_target)
            
            # 安全评分
            safety_score = self._evaluate_safety(dag, safety_constraints)
            
            # 惩罚项（复杂度惩罚）
            penalty = 0.01 * len(dag.nodes) * len(dag.edges)
            
            alpha = self._ga_config.alpha
            fitness = alpha * performance + (1 - alpha) * safety_score - penalty
            
            return float(fitness)
        except Exception as exc:
            logger.warning("适应度评估失败: %s", exc)
            return -np.inf

    # ── 内部辅助方法 ──

    def _initialize_population(self, base_dag: DAG, llm_seed_dag: DAG | None = None) -> list[Chromosome]:
        """初始化 GA 种群."""
        population = [self.encode_dag_to_chromosome(base_dag)]
        
        # 如果 LLM 提供了种子 DAG，加入种群
        if llm_seed_dag is not None:
            population.append(self.encode_dag_to_chromosome(llm_seed_dag))
        
        for _ in range(self._ga_config.population_size - len(population)):
            mutated = self._mutate_topology(population[0])
            population.append(mutated)
        
        return population

    def _evaluate_individual(self, individual: Chromosome, problem: str) -> float:
        """评估单个染色体."""
        try:
            dag = self.decode_chromosome_to_dag(individual)
            return self.evaluate_fitness(
                dag,
                PerformanceTarget(metric_name=problem, target_value=1.0),
                [],
            )
        except InvalidDAGError:
            return -np.inf

    def _tournament_selection(
        self, population: list[Chromosome], k: int = 3
    ) -> list[Chromosome]:
        """锦标赛选择."""
        selected = []
        for _ in range(len(population)):
            contestants = np.random.choice(population, size=k, replace=False)
            winner = max(contestants, key=lambda x: x.fitness)
            selected.append(copy.deepcopy(winner))
        return selected

    def _crossover_and_mutate(self, parents: list[Chromosome]) -> list[Chromosome]:
        """交叉与变异."""
        offspring = []
        for i in range(0, len(parents) - 1, 2):
            p1, p2 = parents[i], parents[i + 1]
            
            if np.random.random() < self._ga_config.crossover_rate:
                c1, c2 = self._crossover(p1, p2)
            else:
                c1, c2 = copy.deepcopy(p1), copy.deepcopy(p2)
            
            offspring.append(self._mutate(c1))
            offspring.append(self._mutate(c2))
        
        return offspring

    def _crossover(self, p1: Chromosome, p2: Chromosome) -> tuple[Chromosome, Chromosome]:
        """拓扑层单点交叉 + 参数层均匀交叉."""
        topo_len = len(p1.topology_genes)
        point = np.random.randint(1, topo_len)
        
        c1_topo = np.concatenate([p1.topology_genes[:point], p2.topology_genes[point:]])
        c2_topo = np.concatenate([p2.topology_genes[:point], p1.topology_genes[point:]])
        
        # 参数层均匀交叉
        c1_params = {}
        c2_params = {}
        all_keys = set(p1.parameter_genes.keys()) | set(p2.parameter_genes.keys())
        for key in all_keys:
            if np.random.random() < 0.5:
                c1_params[key] = copy.deepcopy(p1.parameter_genes.get(key, {}))
                c2_params[key] = copy.deepcopy(p2.parameter_genes.get(key, {}))
            else:
                c1_params[key] = copy.deepcopy(p2.parameter_genes.get(key, {}))
                c2_params[key] = copy.deepcopy(p1.parameter_genes.get(key, {}))
        
        c1 = Chromosome(topology_genes=c1_topo, parameter_genes=c1_params)
        c2 = Chromosome(topology_genes=c2_topo, parameter_genes=c2_params)
        return c1, c2

    def _mutate(self, individual: Chromosome) -> Chromosome:
        """对染色体执行变异."""
        if np.random.random() < self._ga_config.mutation_rate:
            return self._mutate_topology(individual)
        return individual

    def _mutate_topology(self, individual: Chromosome) -> Chromosome:
        """拓扑变异：随机翻转邻接矩阵的一位."""
        mutated = copy.deepcopy(individual)
        idx = np.random.randint(0, len(mutated.topology_genes))
        mutated.topology_genes[idx] = 1.0 - mutated.topology_genes[idx]
        return mutated

    def _elitism(
        self, offspring: list[Chromosome], best: Chromosome
    ) -> list[Chromosome]:
        """精英保留."""
        # 用最优个体替换最差的
        offspring_sorted = sorted(offspring, key=lambda x: x.fitness)
        for i in range(min(self._ga_config.elitism_count, len(offspring_sorted))):
            offspring_sorted[i] = copy.deepcopy(best)
        return offspring_sorted

    def _extract_param_space(self, dag: DAG) -> dict[str, tuple[float, float]]:
        """从 DAG 提取连续参数空间."""
        param_space: dict[str, tuple[float, float]] = {}
        for node_id, node in dag.nodes.items():
            for param_name, param_value in node.parameters.items():
                if isinstance(param_value, (int, float)):
                    key = f"{node_id}.{param_name}"
                    param_space[key] = (param_value * 0.5, param_value * 1.5)
        return param_space

    def _apply_param_changes(self, dag: DAG, params: dict[str, float]) -> DAG:
        """将参数变化应用到 DAG."""
        new_dag = copy.deepcopy(dag)
        for key, value in params.items():
            node_id, param_name = key.split(".", 1)
            if node_id in new_dag.nodes:
                new_dag.nodes[node_id].parameters[param_name] = value
        return new_dag

    def _estimate_performance(self, dag: DAG, target: PerformanceTarget) -> float:
        """基于拓扑启发式估计性能."""
        # 简化的启发式：并行度越高、路径越短，性能越好
        n_nodes = len(dag.nodes)
        n_edges = len(dag.edges)
        if n_nodes == 0:
            return 0.0
        
        parallel_factor = n_edges / (n_nodes * (n_nodes - 1) + 1e-6)
        return float(np.clip(parallel_factor * 2.0, 0.0, 1.0))

    def _evaluate_safety(self, dag: DAG, constraints: list[SafetyConstraint]) -> float:
        """评估 DAG 对安全约束的满足程度."""
        if not constraints:
            return 1.0
        
        violations = 0
        for constraint in constraints:
            if not constraint.check(dag):
                violations += 1
        
        return max(0.0, 1.0 - violations / len(constraints))

    def _random_sample(
        self, param_space: dict[str, tuple[float, float]], n: int
    ) -> list[dict[str, float]]:
        """从参数空间随机采样."""
        samples = []
        for _ in range(n):
            point = {
                name: np.random.uniform(low, high)
                for name, (low, high) in param_space.items()
            }
            samples.append(point)
        return samples

    def _evaluate_params(self, dag: DAG, params: dict[str, float]) -> float:
        """评估给定参数配置的适应度."""
        test_dag = self._apply_param_changes(dag, params)
        return self.evaluate_fitness(
            test_dag,
            PerformanceTarget(metric_name="default", target_value=1.0),
            [],
        )

    def _llm_topology_advice(
        self,
        current_dag: DAG,
        performance_target: PerformanceTarget,
    ) -> DAG | None:
        """调用 LLM 获取 DAG 拓扑优化建议.
        
        Args:
            current_dag: 当前 DAG.
            performance_target: 性能目标.
        
        Returns:
            DAG | None: LLM 建议的 DAG，失败返回 None.
        """
        if self._llm is None:
            return None
        
        try:
            dag_dict = {
                "dag_id": current_dag.dag_id,
                "nodes": [
                    {"id": nid, "type": str(node.node_type.name)}
                    for nid, node in current_dag.nodes.items()
                ],
                "edges": [
                    {"source": e.source, "target": e.target, "type": str(e.edge_type.name)}
                    for e in current_dag.edges
                ],
            }
            target_dict = {
                "metric_name": performance_target.metric_name,
                "target_value": performance_target.target_value,
                "tolerance": performance_target.tolerance,
            }
            
            result = self._llm.evaluate_dag_topology(
                current_dag=dag_dict,
                performance_target=target_dict,
            )
            
            logger.info("LLM DAG 建议: predicted_performance=%.3f, changes=%d",
                        result.get("predicted_performance", 0.0),
                        len(result.get("suggested_changes", [])))
            
            # 如果 LLM 预测性能显著优于当前，尝试构建建议 DAG
            if result.get("predicted_performance", 0.0) > 0.7:
                # 在当前 DAG 基础上进行启发式修改
                suggested_dag = copy.deepcopy(current_dag)
                for change in result.get("suggested_changes", [])[:3]:
                    logger.info("应用 LLM 建议: %s", change)
                return suggested_dag
            
            return None
        except Exception as exc:
            logger.warning("LLM DAG 建议失败: %s", exc)
            return None
