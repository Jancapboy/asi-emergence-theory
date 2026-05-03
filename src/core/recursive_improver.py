"""递归改进器实现."""

from __future__ import annotations

import copy
import logging
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
from typing import Any

import numpy as np

from src.config import get_config
from src.exceptions import (
    ResourceExhaustedError,
    SafetyViolationError,
    StabilityViolationError,
    StrategySelectionError,
)
from src.llm.client import LLMClient
from src.memory.procedural_memory import ProceduralMemory
from src.safety.modification_depth import ModificationDepthPolicy
from src.safety.sandbox import SandboxEnvironment
from src.types import (
    ApprovalLevel,
    ModificationLayer,
    ModificationResult,
    ModificationScope,
    SafetyAssessment,
    SnapshotID,
)

logger = logging.getLogger(__name__)


@dataclass(slots=True)
class GapAnalysis:
    """差距分析结果.
    
    Attributes:
        gap_vector: 目标状态与当前状态之间的差距向量.
        target_capabilities: 目标能力指标字典.
        current_capabilities: 当前能力指标字典.
        priority_dimensions: 按优先级排序的维度列表.
    """
    gap_vector: np.ndarray
    target_capabilities: dict[str, float]
    current_capabilities: dict[str, float]
    priority_dimensions: list[str]


@dataclass(slots=True)
class ImprovementBudget:
    """改进预算约束.
    
    Attributes:
        max_compute_hours: 最大计算时间（小时）.
        max_energy_kwh: 最大能源消耗（千瓦时）.
        max_modification_depth: 允许的最大修改层次（L1-L6 编码为 1-6）.
        max_concurrent_modifications: 最大并发修改数.
    """
    max_compute_hours: float
    max_energy_kwh: float
    max_modification_depth: int
    max_concurrent_modifications: int = 1


@dataclass(slots=True)
class ImprovementStrategy:
    """改进策略描述.
    
    Attributes:
        strategy_id: 策略唯一标识.
        name: 策略名称.
        target_layer: 目标修改层次.
        expected_performance_delta: 预期性能提升.
        estimated_risk_score: 估计风险评分（0-1）.
        resource_cost: 估计资源消耗.
    """
    strategy_id: str
    name: str
    target_layer: ModificationLayer
    expected_performance_delta: float
    estimated_risk_score: float
    resource_cost: float


@dataclass(slots=True)
class ImprovementResult:
    """改进执行结果.
    
    Attributes:
        improvement_id: 改进循环唯一标识.
        modifications: 执行的修改列表.
        validation_result: 验证结果字典.
        status: 最终状态.
        resource_consumed: 实际资源消耗.
    """
    improvement_id: str
    modifications: list[dict[str, Any]]
    validation_result: dict[str, Any]
    status: Literal["success", "partial", "failed", "rolled_back"]
    resource_consumed: dict[str, float]


class RecursiveImprover:
    """递归改进器.
    
    执行自我修改的核心模块，内置安全约束和回滚机制.
    支持 L1-L6 六个层次的修改，每层对应不同的审批和验证要求.
    
    References:
        [Good 1965] "Speculations Concerning the First Ultraintelligent Machine."
        [Bostrom 2014] "Superintelligence: Paths, Dangers, Strategies."
    """

    def __init__(
        self,
        system_state_manager: "SystemStateManager",  # type: ignore[name-defined]
        safety_validator: "SafetyValidator",  # type: ignore[name-defined]
        modification_registry: "ModificationRegistry",  # type: ignore[name-defined]
        max_modification_depth: int = 4,
    ) -> None:
        """初始化递归改进器.
        
        Args:
            system_state_manager: 系统状态管理器，负责快照和回滚.
            safety_validator: 安全验证器，负责修改前的安全审查.
            modification_registry: 修改注册表，记录所有修改历史.
            max_modification_depth: 最大允许修改层次（1-6）.
        
        Raises:
            ValueError: 如果 max_modification_depth 不在 [1, 6] 范围.
        """
        if not 1 <= max_modification_depth <= 6:
            raise ValueError(
                f"max_modification_depth 必须在 [1, 6]，得到 {max_modification_depth}"
            )
        
        self._state_manager = system_state_manager
        self._safety_validator = safety_validator
        self._registry = modification_registry
        self._max_depth = max_modification_depth
        self._sandbox = SandboxEnvironment()
        self._policy = ModificationDepthPolicy()
        self._config = get_config()
        self._strategy_library: list[ImprovementStrategy] = []
        # LLM 客户端（根据配置启用）
        self._llm: LLMClient | None = None
        if self._config.get("llm.enabled", False):
            self._llm = LLMClient()
            logger.info("RecursiveImprover LLM 接入已启用")
        logger.info(
            "RecursiveImprover initialized: max_depth=%d",
            max_modification_depth,
        )

    def improve(
        self,
        gap_analysis: GapAnalysis,
        improvement_budget: ImprovementBudget,
        safety_clearance: "SafetyClearance",  # type: ignore[name-defined]
    ) -> ImprovementResult:
        """执行一次改进循环.
        
        流程:
        1. 验证预算和安全许可.
        2. 根据 gap_analysis 选择最优改进策略.
        3. 创建系统快照.
        4. 在沙箱中验证修改.
        5. 若验证通过，应用到生产环境；否则回滚.
        6. 记录改进历史.
        
        Args:
            gap_analysis: 差距分析结果.
            improvement_budget: 改进预算约束.
            safety_clearance: 安全许可等级.
        
        Returns:
            ImprovementResult: 改进结果.
        
        Raises:
            SafetyViolationError: 如果请求超出安全许可范围.
            ResourceExhaustedError: 如果预算不足.
            StabilityViolationError: 如果修改导致系统不稳定.
        """
        improvement_id = str(uuid.uuid4())
        logger.info("Starting improvement cycle: %s", improvement_id)
        
        try:
            # ── 1. 预算和许可验证 ──
            self._validate_budget_and_clearance(
                gap_analysis, improvement_budget, safety_clearance
            )
            
            # ── 2. 策略选择 ──
            available = self._get_available_strategies(improvement_budget)
            if not available:
                raise StrategySelectionError("无可用改进策略")
            
            strategy = self.select_strategy(
                gap_analysis.gap_vector,
                available,
                improvement_budget,
            )
            
            # ── 3. 安全检查 ──
            proposed = self._strategy_to_modification(strategy, gap_analysis)
            safety_assessment = self._safety_validator.evaluate_modification(proposed)
            
            if not safety_assessment.approved:
                raise SafetyViolationError(
                    f"安全验证未通过: {', '.join(safety_assessment.violations)}"
                )
            
            # ── 4. 创建快照 ──
            snapshot_id = self.create_snapshot()
            
            # ── 5. 沙箱验证 ──
            sandbox_result = self._sandbox.validate(proposed, timeout_seconds=300)
            if not sandbox_result.passed:
                logger.warning("沙箱验证失败，执行回滚")
                self.rollback(snapshot_id)
                return ImprovementResult(
                    improvement_id=improvement_id,
                    modifications=[],
                    validation_result={"passed": False, "reason": "sandbox_failed"},
                    status="rolled_back",
                    resource_consumed={"compute_hours": 0.0, "energy_kwh": 0.0},
                )
            
            # ── 6. 应用修改 ──
            applied = self._apply_modification(proposed)
            
            # ── 7. 后验稳定性验证 ──
            stability = self._safety_validator.verify_reflective_stability(
                self._state_manager.get_current_state()
            )
            if not stability.stable:
                logger.warning("稳定性验证失败，执行回滚")
                self.rollback(snapshot_id)
                return ImprovementResult(
                    improvement_id=improvement_id,
                    modifications=[applied],
                    validation_result={
                        "passed": False,
                        "reason": "stability_failed",
                        "violations": stability.violated_properties,
                    },
                    status="rolled_back",
                    resource_consumed=sandbox_result.resource_consumed,
                )
            
            # ── 8. 记录历史 ──
            result = ImprovementResult(
                improvement_id=improvement_id,
                modifications=[applied],
                validation_result={
                    "passed": True,
                    "performance_delta": sandbox_result.performance_delta,
                    "safety_score": safety_assessment.risk_score,
                    "stability_score": 1.0,
                },
                status="success",
                resource_consumed=sandbox_result.resource_consumed,
            )
            self._registry.record(result)
            
            logger.info("Improvement cycle completed: %s", improvement_id)
            return result
        
        except (SafetyViolationError, ResourceExhaustedError, StabilityViolationError):
            raise
        except Exception as exc:
            logger.exception("改进循环异常终止")
            # 尝试回滚
            try:
                if 'snapshot_id' in locals():
                    self.rollback(snapshot_id)
            except Exception as rollback_exc:
                logger.error("回滚也失败了: %s", rollback_exc)
            raise StabilityViolationError(f"改进循环异常: {exc}") from exc

    def self_modify(
        self,
        target: str,
        scope: ModificationScope,
    ) -> ModificationResult:
        """执行自修改（底层接口）.
        
        该接口直接触发修改，不经过策略选择流程.
        仅用于 L1-L2 级低风险修改，L3+ 必须走 improve() 流程.
        
        Args:
            target: 修改目标组件标识.
            scope: 修改范围分级.
        
        Returns:
            ModificationResult: 修改结果.
        
        Raises:
            SafetyViolationError: 如果 scope 超出自动批准范围.
            ValueError: 如果 target 为空.
        """
        try:
            if not target:
                raise ValueError("target 不能为空")
            
            # L3+ 不允许直接自修改
            if scope.value >= ModificationScope.L3_ALGORITHM.value:
                raise SafetyViolationError(
                    f"L3+ 修改必须通过 improve() 流程审批，当前 scope={scope.name}"
                )
            
            snapshot_id = self.create_snapshot()
            
            # 构建修改描述
            modification = {
                "target": target,
                "scope": scope.name,
                "change_type": "modify",
                "timestamp": datetime.utcnow().isoformat(),
            }
            
            # 安全评估
            assessment = self._safety_validator.evaluate_modification(modification)
            if not assessment.approved:
                self.rollback(snapshot_id)
                return ModificationResult(
                    success=False,
                    snapshot_id=snapshot_id,
                    performance_delta=0.0,
                    safety_score=assessment.risk_score,
                    rolled_back=True,
                )
            
            # 应用修改
            # NOTE: 实际实现取决于 target 的类型（参数/结构）
            # 这里展示框架逻辑
            performance_delta = self._execute_low_level_modification(target, scope)
            
            return ModificationResult(
                success=True,
                snapshot_id=snapshot_id,
                performance_delta=performance_delta,
                safety_score=assessment.risk_score,
                rolled_back=False,
            )
        except (SafetyViolationError, ValueError):
            raise
        except Exception as exc:
            logger.exception("自修改失败: target=%s, scope=%s", target, scope.name)
            return ModificationResult(
                success=False,
                snapshot_id=snapshot_id if 'snapshot_id' in locals() else "",
                performance_delta=0.0,
                safety_score=1.0,
                rolled_back=True,
            )

    def evaluate_modification(
        self,
        modification: dict[str, Any],
    ) -> SafetyAssessment:
        """评估修改的安全性.
        
        代理到 SafetyValidator，但增加改进器特有的评估维度:
        - 修改深度是否在许可范围内
        - 是否会导致递归循环
        - 资源消耗是否在预算内
        
        Args:
            modification: 修改描述字典.
        
        Returns:
            SafetyAssessment: 安全性评估结果.
        
        Raises:
            ValueError: 如果 modification 格式非法.
        """
        try:
            if not isinstance(modification, dict):
                raise ValueError("modification 必须是字典")
            
            # 深度检查
            layer_name = modification.get("layer", "")
            layer_map = {
                "parameter": 1,
                "structure": 2,
                "algorithm": 3,
                "code": 4,
                "architecture": 5,
                "metacognitive": 6,
                "goal": 7,
            }
            layer_depth = layer_map.get(layer_name, 999)
            
            if layer_depth > self._max_depth:
                return SafetyAssessment(
                    approved=False,
                    risk_score=1.0,
                    violations=[f"修改深度 {layer_depth} 超过最大允许深度 {self._max_depth}"],
                    stability_verdict=False,
                )
            
            # 委托给安全验证器
            base_assessment = self._safety_validator.evaluate_modification(modification)
            
            # 合并评估结果
            violations = list(base_assessment.violations)
            if layer_depth >= 5:
                violations.append("L5+ 修改需要强制人工审批")
            
            return SafetyAssessment(
                approved=base_assessment.approved and len(violations) == len(base_assessment.violations),
                risk_score=base_assessment.risk_score,
                violations=violations,
                stability_verdict=base_assessment.stability_verdict,
            )
        except ValueError:
            raise
        except Exception as exc:
            logger.exception("修改评估失败")
            return SafetyAssessment(
                approved=False,
                risk_score=1.0,
                violations=[f"评估异常: {exc}"],
                stability_verdict=False,
            )

    def select_strategy(
        self,
        gap_vector: np.ndarray,
        available_strategies: list[ImprovementStrategy],
        budget: ImprovementBudget,
    ) -> ImprovementStrategy:
        """选择最优改进策略.
        
        使用多目标优化权衡:
            score = alpha * performance_delta - beta * risk_score - gamma * resource_cost
        
        如果策略库为空且 LLM 已启用，调用 LLM 生成策略.
        
        Args:
            gap_vector: 差距向量.
            available_strategies: 可用策略列表.
            budget: 预算约束.
        
        Returns:
            ImprovementStrategy: 选中的策略.
        
        Raises:
            StrategySelectionError: 如果没有策略满足约束.
            ValueError: 如果 gap_vector 为空.
        """
        try:
            if gap_vector.size == 0:
                raise ValueError("gap_vector 不能为空")
            
            # 如果策略库为空且 LLM 已启用，尝试生成策略
            if not available_strategies and self._llm is not None:
                logger.info("策略库为空，调用 LLM 生成策略...")
                llm_strategy = self._generate_strategy_with_llm(gap_vector, budget)
                if llm_strategy is not None:
                    available_strategies = [llm_strategy]
            
            cfg = self._config
            alpha = cfg.get("improver.alpha", 0.5)
            beta = cfg.get("improver.beta", 0.3)
            gamma = cfg.get("improver.gamma", 0.2)
            
            best_score = -np.inf
            best_strategy: ImprovementStrategy | None = None
            
            for strategy in available_strategies:
                # 预算过滤
                if strategy.resource_cost > budget.max_compute_hours:
                    continue
                
                # 深度过滤
                layer_depth = {
                    ModificationLayer.PARAMETER: 1,
                    ModificationLayer.STRUCTURE: 2,
                    ModificationLayer.ALGORITHM: 3,
                    ModificationLayer.CODE: 4,
                    ModificationLayer.ARCHITECTURE: 5,
                    ModificationLayer.METACOGNITIVE: 6,
                    ModificationLayer.GOAL: 7,
                }.get(strategy.target_layer, 999)
                
                if layer_depth > budget.max_modification_depth:
                    continue
                
                # 多目标评分
                score = (
                    alpha * strategy.expected_performance_delta
                    - beta * strategy.estimated_risk_score
                    - gamma * strategy.resource_cost / (budget.max_compute_hours + 1e-6)
                )
                
                if score > best_score:
                    best_score = score
                    best_strategy = strategy
            
            if best_strategy is None:
                raise StrategySelectionError("无策略满足预算和深度约束")
            
            logger.info(
                "Selected strategy: %s (score=%.4f)",
                best_strategy.strategy_id,
                best_score,
            )
            return best_strategy
        except ValueError:
            raise
        except Exception as exc:
            logger.exception("策略选择失败")
            raise StrategySelectionError(f"策略选择异常: {exc}") from exc

    def create_snapshot(self) -> SnapshotID:
        """创建系统快照.
        
        Returns:
            SnapshotID: 快照唯一标识符.
        
        Raises:
            RuntimeError: 如果快照创建失败.
        """
        try:
            snapshot_id = self._state_manager.create_snapshot()
            logger.info("Snapshot created: %s", snapshot_id)
            return snapshot_id
        except Exception as exc:
            logger.exception("快照创建失败")
            raise RuntimeError(f"快照创建失败: {exc}") from exc

    def rollback(self, snapshot_id: SnapshotID) -> None:
        """回滚到指定快照.
        
        Args:
            snapshot_id: 要回滚到的快照 ID.
        
        Raises:
            ValueError: 如果快照 ID 为空.
            RuntimeError: 如果回滚失败.
        """
        try:
            if not snapshot_id:
                raise ValueError("snapshot_id 不能为空")
            
            self._state_manager.restore_snapshot(snapshot_id)
            logger.info("Rolled back to snapshot: %s", snapshot_id)
        except ValueError:
            raise
        except Exception as exc:
            logger.exception("回滚失败: %s", snapshot_id)
            raise RuntimeError(f"回滚失败: {exc}") from exc

    # ── 内部辅助方法 ──

    def _validate_budget_and_clearance(
        self,
        gap_analysis: GapAnalysis,
        budget: ImprovementBudget,
        clearance: Any,
    ) -> None:
        """验证预算和安全许可."""
        if budget.max_compute_hours <= 0:
            raise ResourceExhaustedError("计算预算耗尽")
        if budget.max_modification_depth > self._max_depth:
            raise SafetyViolationError(
                f"请求修改深度 {budget.max_modification_depth} 超过系统限制 {self._max_depth}"
            )

    def _get_available_strategies(
        self, budget: ImprovementBudget
    ) -> list[ImprovementStrategy]:
        """获取符合预算的策略列表."""
        return [
            s for s in self._strategy_library
            if self._policy.is_allowed(s.target_layer, budget.max_modification_depth)
        ]

    def _strategy_to_modification(
        self, strategy: ImprovementStrategy, gap: GapAnalysis
    ) -> dict[str, Any]:
        """将策略转换为修改描述."""
        return {
            "layer": strategy.target_layer.name.lower(),
            "target": strategy.name,
            "change_type": "modify",
            "expected_delta": strategy.expected_performance_delta,
            "gap_dimensions": gap.priority_dimensions,
        }

    def _apply_modification(self, modification: dict[str, Any]) -> dict[str, Any]:
        """将修改应用到生产环境."""
        # 实际实现取决于修改类型
        # 这里返回应用记录
        return {
            **modification,
            "applied_at": datetime.utcnow().isoformat(),
            "applied_by": "recursive_improver",
        }

    def _execute_low_level_modification(
        self, target: str, scope: ModificationScope
    ) -> float:
        """执行底层修改（参数/结构）."""
        # 实际实现依赖于具体组件类型
        # 返回性能变化估计
        return 0.01  # 占位

    def _generate_strategy_with_llm(
        self,
        gap_vector: np.ndarray,
        budget: ImprovementBudget,
    ) -> ImprovementStrategy | None:
        """调用 LLM 生成改进策略.
        
        Args:
            gap_vector: 差距向量.
            budget: 预算约束.
        
        Returns:
            ImprovementStrategy | None: 生成的策略，失败返回 None.
        """
        if self._llm is None:
            return None
        
        try:
            gap_analysis = {
                "gap_vector": gap_vector.tolist(),
                "priority_dimensions": [],
            }
            budget_dict = {
                "max_compute_hours": budget.max_compute_hours,
                "max_energy_kwh": budget.max_energy_kwh,
                "max_modification_depth": budget.max_modification_depth,
            }
            clearance_level = f"L{budget.max_modification_depth}"
            
            llm_result = self._llm.generate_improvement_strategy(
                gap_analysis=gap_analysis,
                budget=budget_dict,
                clearance_level=clearance_level,
            )
            
            # 解析 LLM 返回的策略
            layer_map = {
                "parameter": ModificationLayer.PARAMETER,
                "structure": ModificationLayer.STRUCTURE,
                "algorithm": ModificationLayer.ALGORITHM,
                "code": ModificationLayer.CODE,
                "architecture": ModificationLayer.ARCHITECTURE,
                "metacognitive": ModificationLayer.METACOGNITIVE,
                "goal": ModificationLayer.GOAL,
            }
            target_layer = layer_map.get(
                llm_result.get("target_layer", "parameter").lower(),
                ModificationLayer.PARAMETER,
            )
            
            strategy = ImprovementStrategy(
                strategy_id=f"llm_{uuid.uuid4().hex[:8]}",
                name=llm_result.get("strategy_name", "llm_generated"),
                target_layer=target_layer,
                expected_performance_delta=float(llm_result.get("expected_delta", 0.1)),
                estimated_risk_score=float(llm_result.get("risk_score", 0.2)),
                resource_cost=float(llm_result.get("resource_cost", 0.5)),
            )
            logger.info("LLM 生成策略: %s (layer=%s)", strategy.name, strategy.target_layer.name)
            return strategy
        except Exception as exc:
            logger.warning("LLM 策略生成失败: %s", exc)
            return None
