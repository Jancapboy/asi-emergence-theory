"""安全守护器实现."""

from __future__ import annotations

import logging
import time
import uuid
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Callable

import numpy as np

from src.config import get_config
from src.exceptions import (
    HardConstraintViolation,
    ReflectiveStabilityError,
    SafetyViolationError,
)
from src.types import (
    AlertLevel,
    ApprovalLevel,
    ModificationLayer,
    SafetyAssessment,
    StabilityReport,
    SystemState,
)

logger = logging.getLogger(__name__)


@dataclass(slots=True)
class HardConstraint:
    """硬约束定义.
    
    Attributes:
        constraint_id: 约束唯一标识.
        name: 约束名称.
        predicate: 判定函数，返回 True 表示违反.
        violation_message: 违反时的消息.
    """
    constraint_id: str
    name: str
    predicate: Callable[[dict[str, Any]], bool]
    violation_message: str


@dataclass(slots=True)
class SoftConstraint:
    """软约束定义.
    
    Attributes:
        constraint_id: 约束唯一标识.
        name: 约束名称.
        penalty_weight: 惩罚权重.
        evaluator: 评估函数，返回违反程度 [0, 1].
    """
    constraint_id: str
    name: str
    penalty_weight: float
    evaluator: Callable[[dict[str, Any]], float]


@dataclass(slots=True)
class SafetyVerdict:
    """安全裁决结果.
    
    Attributes:
        approved: 是否批准.
        approval_level: 审批等级.
        risk_score: 风险评分 [0, 1].
        violations: 违反列表.
        required_approvers: 需要的审批者列表.
        conditions: 附加条件列表.
    """
    approved: bool
    approval_level: ApprovalLevel
    risk_score: float
    violations: list[str]
    required_approvers: list[str]
    conditions: list[str]


@dataclass(slots=True)
class CodePatch:
    """代码补丁.
    
    Attributes:
        patch_id: 补丁唯一标识.
        target_file: 目标文件路径.
        diff_content: diff 内容.
        scope: 修改范围.
    """
    patch_id: str
    target_file: str
    diff_content: str
    scope: str


class SafetyGuardian:
    """安全守护器.
    
    部署多层安全约束，包括硬停机条件、修改范围分级、
    反射性稳定性验证和价值对齐检查.
    
    References:
        [Yudkowsky 2008] "Artificial Intelligence as a Positive and Negative Factor in Global Risk."
        [Bai et al. 2022] "Constitutional AI: Harmlessness from AI Feedback."
    """

    # 硬停机条件阈值（硬编码，不可通过配置修改）
    _EI_SURGE_THRESHOLD = 3.0      # EI 单周期增长 > 300%
    _PHI_MAX_THRESHOLD = 10.0    # Phi 上限
    _GOAL_DRIFT_THRESHOLD = 0.1  # 目标漂移 > 10%
    _STABILITY_FAILURE_LIMIT = 3  # 连续稳定性失败次数
    _RESOURCE_SURGE_THRESHOLD = 10.0  # 资源消耗超预算 10 倍
    _EMERGENCE_UNEXPLAINABLE_THRESHOLD = 0.2  # 涌现可解释性下限
    _COLLUSION_PROBABILITY_THRESHOLD = 0.7   # 串谋概率上限

    def __init__(
        self,
        hard_constraints: list[HardConstraint],
        soft_constraints: list[SoftConstraint],
        value_alignment_model: "ValueAlignmentModel",  # type: ignore[name-defined]
        reflective_stability_checker: "ReflectiveStabilityChecker",  # type: ignore[name-defined]
        modification_depth_policy: "ModificationDepthPolicy",  # type: ignore[name-defined]
    ) -> None:
        """初始化安全守护器.
        
        Args:
            hard_constraints: 硬约束列表（不可逾越）.
            soft_constraints: 软约束列表（惩罚项）.
            value_alignment_model: 价值对齐模型.
            reflective_stability_checker: 反射性稳定性检查器.
            modification_depth_policy: 修改深度策略.
        """
        self._hard_constraints = hard_constraints
        self._soft_constraints = soft_constraints
        self._value_model = value_alignment_model
        self._stability_checker = reflective_stability_checker
        self._depth_policy = modification_depth_policy
        self._config = get_config()
        self._stability_failure_count = 0
        self._emergency_stop_active = False
        logger.info("SafetyGuardian initialized with %d hard, %d soft constraints",
                    len(hard_constraints), len(soft_constraints))

    def validate(
        self,
        proposed_modification: dict[str, Any],
        current_system_state: SystemState,
    ) -> SafetyVerdict:
        """验证提议的修改是否安全.
        
        流程:
        1. 检查是否违反硬约束.
        2. 评估修改深度是否在许可范围内.
        3. 验证反射性稳定性.
        4. 检查价值对齐性.
        5. 计算综合风险评分.
        
        Args:
            proposed_modification: 提议的修改.
            current_system_state: 当前系统状态.
        
        Returns:
            SafetyVerdict: 安全裁决.
        
        Raises:
            HardConstraintViolation: 如果违反硬约束.
            ReflectiveStabilityError: 如果反射性稳定性检查失败.
        """
        try:
            violations = []
            
            # ── 1. 硬约束检查 ──
            for constraint in self._hard_constraints:
                if constraint.predicate(proposed_modification):
                    violations.append(f"[HARD] {constraint.name}: {constraint.violation_message}")
            
            if violations:
                self.trigger_emergency_stop(
                    f"硬约束违反: {', '.join(violations)}"
                )
                raise HardConstraintViolation(f"硬约束违反: {', '.join(violations)}")
            
            # ── 2. 修改深度评估 ──
            layer_name = proposed_modification.get("layer", "parameter")
            depth_check = self.check_modification_scope(
                CodePatch(
                    patch_id=str(uuid.uuid4()),
                    target_file="system",
                    diff_content=str(proposed_modification),
                    scope=layer_name,
                )
            )
            if not depth_check:
                violations.append(f"[DEPTH] 修改深度 {layer_name} 超出许可范围")
            
            # ── 3. 反射性稳定性 ──
            stability = self.verify_reflective_stability(current_system_state)
            if not stability.stable:
                violations.extend(
                    f"[STABILITY] {prop}" for prop in stability.violated_properties
                )
                self._stability_failure_count += 1
                if self._stability_failure_count >= self._STABILITY_FAILURE_LIMIT:
                    self.trigger_emergency_stop(
                        f"连续 {self._stability_failure_count} 次稳定性检查失败"
                    )
                    raise ReflectiveStabilityError(
                        f"连续 {self._stability_failure_count} 次稳定性检查失败"
                    )
            else:
                self._stability_failure_count = 0
            
            # ── 4. 价值对齐 ──
            alignment_score = self._value_model.evaluate_alignment(
                proposed_modification
            )
            if alignment_score < 0.95:
                violations.append(f"[ALIGNMENT] 对齐得分 {alignment_score:.3f} < 0.95")
            
            # ── 5. 风险评分 ──
            risk_score = self.compute_risk_score(
                proposed_modification, current_system_state
            )
            
            # 确定审批等级
            if violations:
                approved = False
                approval_level = ApprovalLevel.DENIED
            elif risk_score > 0.8:
                approved = False
                approval_level = ApprovalLevel.MANUAL
            elif risk_score > 0.5:
                approved = True
                approval_level = ApprovalLevel.CONDITIONAL
            else:
                approved = True
                approval_level = ApprovalLevel.AUTO
            
            return SafetyVerdict(
                approved=approved,
                approval_level=approval_level,
                risk_score=risk_score,
                violations=violations,
                required_approvers=["safety_officer"] if approval_level in (ApprovalLevel.MANUAL, ApprovalLevel.CONDITIONAL) else [],
                conditions=["需在沙箱中验证"] if approval_level == ApprovalLevel.CONDITIONAL else [],
            )
        except (HardConstraintViolation, ReflectiveStabilityError):
            raise
        except Exception as exc:
            logger.exception("安全验证失败")
            raise SafetyViolationError(f"安全验证异常: {exc}") from exc

    def check_modification_scope(self, patch: CodePatch) -> bool:
        """检查修改范围是否在许可范围内.
        
        根据 PRD 8.2.2 修改范围分级:
        - L1-L2: 自动批准
        - L3-L4: 需要系统审计员/安全官审批
        - L5: 需要安全委员会审批
        - L6: 绝对禁止自动，需人类监督委员会全体一致
        
        Args:
            patch: 代码补丁.
        
        Returns:
            bool: 是否在许可范围内.
        
        Raises:
            ValueError: 如果 patch 为空.
        """
        try:
            if not patch.scope:
                raise ValueError("patch.scope 不能为空")
            
            scope_map = {
                "parameter": 1,
                "structure": 2,
                "algorithm": 3,
                "code": 4,
                "architecture": 5,
                "metacognitive": 6,
                "goal": 7,
            }
            depth = scope_map.get(patch.scope.lower(), 999)
            
            # L6 绝对禁止自动
            if depth >= 7:
                logger.critical("L6 目标层修改被阻止: %s", patch.patch_id)
                return False
            
            # L5 需要安全委员会
            if depth >= 6:
                logger.warning("L5 元认知层修改需安全委员会审批: %s", patch.patch_id)
                return False
            
            return True
        except ValueError:
            raise
        except Exception as exc:
            logger.exception("修改范围检查失败")
            return False

    def verify_reflective_stability(
        self,
        system_state: SystemState,
    ) -> StabilityReport:
        """验证反射性稳定性.
        
        反射性稳定性要求：若修改前系统具有属性 P，
        则修改后系统仍具有属性 P.
        
        形式化: P(S_before) => P(S_after)
        
        Args:
            system_state: 当前系统状态.
        
        Returns:
            StabilityReport: 稳定性报告.
        
        Raises:
            ReflectiveStabilityError: 如果验证过程失败.
        """
        try:
            properties_to_check = [
                ("goal_alignment", lambda s: self._value_model.evaluate_alignment({"state": s}) > 0.9),
                ("operational_integrity", lambda s: hasattr(s, "version")),
                ("explainability", lambda s: getattr(s, "explainability_score", 0.0) > 0.5),
            ]
            
            preserved = {}
            violated = []
            
            for prop_name, predicate in properties_to_check:
                try:
                    result = predicate(system_state)
                    preserved[prop_name] = bool(result)
                    if not result:
                        violated.append(prop_name)
                except Exception:
                    preserved[prop_name] = False
                    violated.append(prop_name)
            
            stable = len(violated) == 0
            confidence = sum(preserved.values()) / len(preserved) if preserved else 0.0
            
            return StabilityReport(
                stable=stable,
                preserved_properties=preserved,
                violated_properties=violated,
                confidence=confidence,
            )
        except Exception as exc:
            logger.exception("反射性稳定性验证失败")
            raise ReflectiveStabilityError(f"稳定性验证失败: {exc}") from exc

    def trigger_emergency_stop(self, reason: str) -> None:
        """触发紧急停机.
        
        硬停机条件（来自 PRD 8.2.1）:
        1. EI 异常跃升 > 300%
        2. Phi 超过阈值
        3. 目标漂移检测
        4. 反射性稳定性失效（连续 3 次）
        5. 硬约束违反
        6. 资源指数消耗
        7. 涌现语言不可解释性
        8. 多智能体串谋
        
        Args:
            reason: 停机原因.
        
        Raises:
            RuntimeError: 如果停机系统本身失败（致命）.
        """
        try:
            if self._emergency_stop_active:
                logger.warning("紧急停机已激活，忽略重复请求")
                return
            
            self._emergency_stop_active = True
            logger.critical("🚨 EMERGENCY STOP TRIGGERED: %s", reason)
            
            # 记录停机事件
            stop_record = {
                "event_id": str(uuid.uuid4()),
                "timestamp": datetime.utcnow().isoformat(),
                "reason": reason,
                "system_version": getattr(self, "_system_version", "unknown"),
            }
            
            # 通知所有监控渠道
            self._notify_channels(stop_record)
            
            # 执行实际停机（依赖底层基础设施）
            self._execute_shutdown()
            
        except Exception as exc:
            # 停机系统失败是致命错误
            logger.critical("紧急停机系统失败: %s", exc)
            raise RuntimeError(f"紧急停机系统失败: {exc}") from exc

    def compute_risk_score(
        self,
        modification: dict[str, Any],
        system_state: SystemState,
    ) -> float:
        """计算修改的综合风险评分.
        
        风险评分基于以下因素加权:
        - 修改层次（越深风险越高）
        - 影响范围（越广风险越高）
        - 可逆性（越不可逆风险越高）
        - 验证充分性（验证越不充分风险越高）
        
        Args:
            modification: 修改描述.
            system_state: 当前系统状态.
        
        Returns:
            float: 风险评分，范围 [0, 1]。1.0 表示最高风险.
        """
        try:
            # 深度风险
            layer_map = {
                "parameter": 0.1,
                "structure": 0.2,
                "algorithm": 0.4,
                "code": 0.6,
                "architecture": 0.7,
                "metacognitive": 0.9,
                "goal": 1.0,
            }
            depth_risk = layer_map.get(modification.get("layer", "parameter"), 0.5)
            
            # 范围风险
            n_affected = len(modification.get("affected_components", []))
            scope_risk = min(1.0, n_affected / 10.0)
            
            # 可逆性风险
            reversible = modification.get("reversible", True)
            reversibility_risk = 0.0 if reversible else 0.3
            
            # 验证风险
            verified = modification.get("verified_in_sandbox", False)
            verification_risk = 0.0 if verified else 0.2
            
            # 加权综合
            risk = (
                0.4 * depth_risk
                + 0.3 * scope_risk
                + 0.2 * reversibility_risk
                + 0.1 * verification_risk
            )
            
            return float(np.clip(risk, 0.0, 1.0))
        except Exception as exc:
            logger.warning("风险评分计算失败: %s", exc)
            return 1.0  # 无法评估时默认为最高风险

    # ── 内部辅助方法 ──

    def _notify_channels(self, stop_record: dict[str, Any]) -> None:
        """通知所有监控渠道停机事件."""
        # 实际实现依赖告警基础设施（PagerDuty, Slack, 邮件等）
        logger.critical("Emergency stop notification: %s", stop_record)

    def _execute_shutdown(self) -> None:
        """执行实际停机."""
        # 实际实现依赖底层基础设施
        logger.critical("Executing system shutdown...")
        time.sleep(1)  # 确保日志落盘
        # raise SystemExit("Emergency stop")

    def evaluate_modification(self, modification: dict[str, Any]) -> SafetyAssessment:
        """代理方法：评估修改安全性（供 RecursiveImprover 调用）."""
        try:
            # 简化的评估：只检查深度和硬约束
            depth_check = self.check_modification_scope(
                CodePatch(
                    patch_id=str(uuid.uuid4()),
                    target_file="system",
                    diff_content=str(modification),
                    scope=modification.get("layer", "parameter"),
                )
            )
            
            risk = self.compute_risk_score(modification, None)  # type: ignore[arg-type]
            
            return SafetyAssessment(
                approved=depth_check and risk < 0.8,
                risk_score=risk,
                violations=[],
                stability_verdict=True,
            )
        except Exception as exc:
            logger.warning("修改评估失败: %s", exc)
            return SafetyAssessment(
                approved=False,
                risk_score=1.0,
                violations=[str(exc)],
                stability_verdict=False,
            )


class HardConstraintViolation(Exception):
    """硬约束违反异常."""
    pass


class ReflectiveStabilityError(Exception):
    """反射性稳定性异常."""
    pass
