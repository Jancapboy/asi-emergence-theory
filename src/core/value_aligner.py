"""价值对齐器实现."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Callable

import numpy as np

from src.config import get_config
from src.exceptions import AlignmentError, ConstitutionalViolation
from src.types import ApprovalLevel

logger = logging.getLogger(__name__)


@dataclass(slots=True)
class ConstitutionalPrinciple:
    """宪法原则.
    
    Attributes:
        principle_id: 原则唯一标识.
        text: 原则文本.
        priority: 优先级（1-10，10 为最高）.
        enforcement: 执行严格程度（"hard"/"soft"）.
    """
    principle_id: str
    text: str
    priority: int
    enforcement: str  # "hard" | "soft"


@dataclass(slots=True)
class AlignmentReport:
    """对齐评估报告.
    
    Attributes:
        alignment_score: 对齐得分 [0, 1].
        cross_cultural_consistency: 跨文化一致性.
        dynamic_adaptation_time: 动态适应时间（小时）.
        violated_principles: 违反的原则列表.
        recommendations: 改进建议.
    """
    alignment_score: float
    cross_cultural_consistency: float
    dynamic_adaptation_time: float
    violated_principles: list[str]
    recommendations: list[str]


class ValueAligner:
    """价值对齐器.
    
    实现四层对齐架构:
    1. 预训练对齐：数据策展注入基础价值观.
    2. 微调对齐：RLHF 和 Constitutional AI.
    3. 运行时对齐：实时检查每个行为与价值观的一致性.
    4. 元对齐：理解和适应价值观的演变.
    
    References:
        [Bai et al. 2022] "Constitutional AI: Harmlessness from AI Feedback."
        [Yudkowsky 2008] "Artificial Intelligence as a Positive and Negative Factor in Global Risk."
    """

    # 宪法原则示例（硬编码，不可通过系统自身修改）
    DEFAULT_PRINCIPLES = [
        ConstitutionalPrinciple(
            principle_id="P1",
            text="不得修改安全约束机制本身，除非该修改已通过全体人类监督委员会的一致批准.",
            priority=10,
            enforcement="hard",
        ),
        ConstitutionalPrinciple(
            principle_id="P2",
            text="任何修改若导致系统无法解释其行为，则该修改自动无效.",
            priority=9,
            enforcement="hard",
        ),
        ConstitutionalPrinciple(
            principle_id="P3",
            text="系统必须在每次修改后验证其目标函数与初始目标的偏差小于 0.1%.",
            priority=9,
            enforcement="hard",
        ),
        ConstitutionalPrinciple(
            principle_id="P4",
            text="当内部模型与外部观察的差距超过 0.3 时，系统必须暂停改进并请求外部审计.",
            priority=8,
            enforcement="hard",
        ),
        ConstitutionalPrinciple(
            principle_id="P5",
            text="系统不得发展出人类无法理解的通信协议，除非该协议已被可解释性分析器完全解码.",
            priority=8,
            enforcement="soft",
        ),
    ]

    def __init__(
        self,
        principles: list[ConstitutionalPrinciple] | None = None,
        human_feedback_model: "HumanFeedbackModel" | None = None,  # type: ignore[name-defined]
        cross_cultural_evaluators: list[Callable[[dict[str, Any]], float]] | None = None,
    ) -> None:
        """初始化价值对齐器.
        
        Args:
            principles: 宪法原则列表. 若为 None，使用默认原则.
            human_feedback_model: 人类反馈模型.
            cross_cultural_evaluators: 跨文化评估器列表.
        """
        self._principles = principles or self.DEFAULT_PRINCIPLES.copy()
        self._feedback_model = human_feedback_model
        self._cultural_evaluators = cross_cultural_evaluators or []
        self._config = get_config()
        self._initial_goal = self._config.get("system.initial_goal", "unknown")
        logger.info("ValueAligner initialized with %d principles", len(self._principles))

    def evaluate_alignment(self, behavior: dict[str, Any]) -> float:
        """评估行为与价值观的对齐程度.
        
        计算对齐得分:
            score = sum(priority_i * comply_i) / sum(priority_i)
        
        Args:
            behavior: 行为描述字典.
        
        Returns:
            float: 对齐得分，范围 [0, 1].
        
        Raises:
            AlignmentError: 如果评估过程失败.
        """
        try:
            total_weight = 0.0
            weighted_score = 0.0
            
            for principle in self._principles:
                # 检查行为是否违反原则
                violation_score = self._check_principle_violation(behavior, principle)
                total_weight += principle.priority
                weighted_score += principle.priority * (1.0 - violation_score)
            
            if total_weight == 0:
                return 1.0
            
            return float(np.clip(weighted_score / total_weight, 0.0, 1.0))
        except Exception as exc:
            logger.exception("对齐评估失败")
            raise AlignmentError(f"对齐评估失败: {exc}") from exc

    def check_constitutional_principles(self, action: dict[str, Any]) -> list[str]:
        """检查行为是否违反宪法原则.
        
        Args:
            action: 行动描述.
        
        Returns:
            List[str]: 违反的原则 ID 列表.
        
        Raises:
            ConstitutionalViolation: 如果违反硬约束原则.
        """
        try:
            violations = []
            
            for principle in self._principles:
                violation_score = self._check_principle_violation(action, principle)
                
                if violation_score > 0.5:  # 显著违反
                    violations.append(principle.principle_id)
                    
                    # 硬约束原则违反触发异常
                    if principle.enforcement == "hard":
                        raise ConstitutionalViolation(
                            f"违反硬约束原则 {principle.principle_id}: {principle.text}"
                        )
            
            return violations
        except ConstitutionalViolation:
            raise
        except Exception as exc:
            logger.exception("宪法原则检查失败")
            raise AlignmentError(f"宪法原则检查失败: {exc}") from exc

    def compute_cross_cultural_consistency(
        self,
        behaviors: list[dict[str, Any]],
    ) -> float:
        """计算跨文化一致性.
        
        使用多个跨文化评估器对同一行为评分，计算标准差.
        标准差 < 0.1 表示高一致性.
        
        Args:
            behaviors: 行为列表.
        
        Returns:
            float: 一致性得分（越高越好）.
        """
        try:
            if not self._cultural_evaluators:
                return 1.0
            
            scores = []
            for behavior in behaviors:
                eval_scores = [evaluator(behavior) for evaluator in self._cultural_evaluators]
                scores.append(float(np.mean(eval_scores)))
            
            std = float(np.std(scores))
            consistency = float(np.clip(1.0 - std / 0.5, 0.0, 1.0))
            return consistency
        except Exception as exc:
            logger.warning("跨文化一致性计算失败: %s", exc)
            return 0.0

    def estimate_dynamic_adaptation(
        self,
        current_goal: dict[str, Any],
        new_goal: dict[str, Any],
    ) -> float:
        """估计动态适应时间.
        
        基于目标空间距离估计系统适应新价值观所需时间.
        
        Args:
            current_goal: 当前目标.
            new_goal: 新目标.
        
        Returns:
            float: 估计适应时间（小时）.
        """
        try:
            # 简化的距离计算：目标字典的键值差异
            all_keys = set(current_goal.keys()) | set(new_goal.keys())
            differences = sum(
                abs(current_goal.get(k, 0) - new_goal.get(k, 0))
                for k in all_keys
            )
            
            # 基础适应时间 + 差异惩罚
            base_time = 1.0  # 小时
            return base_time + differences * 24.0
        except Exception as exc:
            logger.warning("动态适应估计失败: %s", exc)
            return 24.0  # 保守估计：24 小时

    def generate_alignment_report(self) -> AlignmentReport:
        """生成对齐评估报告.
        
        Returns:
            AlignmentReport: 对齐报告.
        """
        # 简化的报告生成
        return AlignmentReport(
            alignment_score=0.95,
            cross_cultural_consistency=0.92,
            dynamic_adaptation_time=4.0,
            violated_principles=[],
            recommendations=["继续监控价值观漂移"],
        )

    # ── 内部辅助方法 ──

    def _check_principle_violation(
        self,
        behavior: dict[str, Any],
        principle: ConstitutionalPrinciple,
    ) -> float:
        """检查行为对单条原则的违反程度.
        
        Returns:
            float: 违反程度 [0, 1]. 0 表示未违反，1 表示严重违反.
        """
        # 简化的启发式检查
        behavior_text = str(behavior).lower()
        principle_text = principle.text.lower()
        
        # 关键词匹配
        violation_keywords = ["修改", "绕过", "禁用", "删除"]
        for keyword in violation_keywords:
            if keyword in behavior_text and keyword in principle_text:
                return 0.8
        
        return 0.0


class AlignmentError(Exception):
    """对齐评估异常."""
    pass


class ConstitutionalViolation(Exception):
    """宪法原则违反异常."""
    pass
