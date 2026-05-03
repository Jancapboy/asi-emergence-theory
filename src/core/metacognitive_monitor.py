"""元认知监控器实现."""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Protocol

import numpy as np
from numpy.typing import NDArray

from src.config import get_config
from src.exceptions import CalibrationError, ModelGapError
from src.llm.client import LLMClient
from src.types import BlindSpot

logger = logging.getLogger(__name__)

FloatArray = NDArray[np.float64]


@dataclass(slots=True)
class ModelState:
    """模型状态估计.
    
    Attributes:
        estimated_capabilities: 维度→能力估计值的映射.
        estimated_limitations: 已知局限性列表.
        confidence_distribution: 维度→置信度分布的映射.
        timestamp: 状态估计时间.
    """
    estimated_capabilities: dict[str, float]
    estimated_limitations: list[str]
    confidence_distribution: dict[str, float]
    timestamp: datetime


@dataclass(slots=True)
class Observation:
    """外部观察记录.
    
    Attributes:
        behavior: 观察到的行为描述.
        outcome: 实际结果.
        prediction: 预测结果（若有）.
        timestamp: 观察时间.
    """
    behavior: str
    outcome: Any
    prediction: Any | None
    timestamp: datetime


@dataclass(slots=True)
class MetricsSnapshot:
    """性能指标快照.
    
    Attributes:
        task_performance: 任务成功率.
        resource_efficiency: 资源使用效率.
        robustness_score: 稳健性评分.
        learning_speed: 学习速度.
        timestamp: 快照时间.
    """
    task_performance: float
    resource_efficiency: float
    robustness_score: float
    learning_speed: float
    timestamp: datetime


@dataclass(slots=True)
class MetaCognitiveReport:
    """元认知监控报告.
    
    Attributes:
        self_model_accuracy: 自我模型准确率.
        confidence_calibration_error: 置信度校准误差（ECE）.
        model_gap: 内部模型与外部观察的差距.
        blind_spots: 认知盲区列表.
        cognitive_resource_allocation: 认知资源分配建议.
        recommended_actions: 推荐行动列表.
    """
    self_model_accuracy: float
    confidence_calibration_error: float
    model_gap: float
    blind_spots: list[BlindSpot]
    cognitive_resource_allocation: dict[str, float]
    recommended_actions: list[str]


class InternalSelfModel(Protocol):
    """内部自我模型协议."""
    def estimate(self, dimensions: list[str]) -> ModelState:
        ...


class ExternalObservationModel(Protocol):
    """外部观察模型协议."""
    def observe(self, n_samples: int) -> list[Observation]:
        ...


class CalibrationHistory(Protocol):
    """校准历史协议."""
    def record(self, prediction: Any, confidence: float, outcome: Any) -> None:
        ...
    
    def get_recent(self, n: int) -> list[tuple[Any, float, Any]]:
        ...


class MetaCognitiveMonitor:
    """元认知监控器.
    
    实现五级自我建模中的 L3-L5 功能，
    持续评估系统对自身状态的理解精度.
    
    References:
        [Shinn et al. 2023] "Reflexion: Self-Reflective Agents."
        [Fallenstein & Soares 2015] "Reflective Oracles: A Foundation for Classical Game Theory."
    """

    def __init__(
        self,
        self_model: InternalSelfModel,
        observation_model: ExternalObservationModel,
        calibration_history: CalibrationHistory,
        gap_threshold: float = 0.3,
    ) -> None:
        """初始化元认知监控器.
        
        Args:
            self_model: 内部自我模型.
            observation_model: 外部观察模型.
            calibration_history: 校准历史记录.
            gap_threshold: 触发深度自审的模型差距阈值.
        
        Raises:
            ValueError: 如果 gap_threshold 不在 (0, 1) 范围.
        """
        if not 0.0 < gap_threshold < 1.0:
            raise ValueError(f"gap_threshold 必须在 (0, 1)，得到 {gap_threshold}")
        
        self._self_model = self_model
        self._observation_model = observation_model
        self._calibration_history = calibration_history
        self._gap_threshold = gap_threshold
        self._config = get_config()
        self._regression_depth_limit = 3  # 无限回归截断深度
        # LLM 客户端（根据配置启用）
        self._llm: LLMClient | None = None
        if self._config.get("llm.enabled", False):
            self._llm = LLMClient()
            logger.info("MetaCognitiveMonitor LLM 接入已启用")
        logger.info("MetaCognitiveMonitor initialized: gap_threshold=%.2f", gap_threshold)

    def monitor(
        self,
        internal_model_state: ModelState,
        external_observations: list[Observation],
        performance_metrics: MetricsSnapshot,
    ) -> MetaCognitiveReport:
        """执行元认知监控.
        
        流程:
        1. 计算内部模型与外部观察的差距.
        2. 评估置信度校准误差.
        3. 识别认知盲区.
        4. 推荐认知资源重新分配.
        5. 检查无限回归深度，必要时截断.
        
        Args:
            internal_model_state: 内部模型状态.
            external_observations: 外部观察列表.
            performance_metrics: 性能指标快照.
        
        Returns:
            MetaCognitiveReport: 元认知监控报告.
        
        Raises:
            ModelGapError: 如果模型差距计算失败.
            CalibrationError: 如果校准评估失败.
        """
        try:
            # ── 1. 模型差距 ──
            external_estimate = self._build_external_model(external_observations)
            model_gap = self.compute_model_gap(
                internal_model_state, external_estimate, distance_metric="kl_divergence"
            )
            
            # ── 2. 置信度校准 ──
            predictions = [
                (obs.prediction, internal_model_state.confidence_distribution.get(obs.behavior, 0.5))
                for obs in external_observations
                if obs.prediction is not None
            ]
            outcomes = [obs.outcome for obs in external_observations if obs.prediction is not None]
            
            ece = 0.0
            if predictions and outcomes:
                ece = self.calibrate_confidence(predictions, outcomes)
            
            # ── 3. 盲区识别 ──
            coverage_map = self._build_coverage_map(
                internal_model_state, external_observations, performance_metrics
            )
            blind_spots = self.identify_blind_spots(coverage_map, threshold=0.2)
            
            # ── 4. 资源分配建议 ──
            resource_allocation = self._allocate_resources(blind_spots, model_gap)
            
            # ── 5. 行动推荐 ──
            actions = self._generate_recommendations(model_gap, blind_spots, ece)
            
            # ── 6. 自我模型准确率 ──
            self_model_accuracy = self._compute_self_model_accuracy(
                internal_model_state, external_observations
            )
            
            # ── 7. LLM 增强自我反思（若启用） ──
            if self._llm is not None:
                llm_reflection = self._llm_enhanced_reflection(
                    internal_model_state, external_observations, performance_metrics, blind_spots
                )
                if llm_reflection:
                    # 合并 LLM 发现的盲区
                    existing_dims = {bs.dimension for bs in blind_spots}
                    for llm_bs in llm_reflection.get("blind_spots", []):
                        dim = llm_bs.get("dimension", "")
                        if dim and dim not in existing_dims:
                            blind_spots.append(
                                BlindSpot(
                                    dimension=dim,
                                    coverage=0.0,
                                    severity=llm_bs.get("severity", "medium"),
                                    mitigation_strategy=llm_bs.get("description", "LLM 建议增加观测"),
                                )
                            )
                    # 合并推荐行动
                    for rec in llm_reflection.get("recommendations", []):
                        if rec not in actions:
                            actions.append(f"[LLM] {rec}")
                    # 可选：用 LLM 的 model_gap 覆盖（如果差异显著）
                    llm_gap = llm_reflection.get("model_gap")
                    if llm_gap is not None and abs(llm_gap - model_gap) > 0.1:
                        logger.info("LLM 修正 model_gap: %.3f -> %.3f", model_gap, llm_gap)
                        model_gap = llm_gap
            
            report = MetaCognitiveReport(
                self_model_accuracy=self_model_accuracy,
                confidence_calibration_error=ece,
                model_gap=model_gap,
                blind_spots=blind_spots,
                cognitive_resource_allocation=resource_allocation,
                recommended_actions=actions,
            )
            
            logger.info(
                "Meta-cognitive report: accuracy=%.3f, gap=%.3f, ECE=%.3f, blind_spots=%d",
                self_model_accuracy,
                model_gap,
                ece,
                len(blind_spots),
            )
            return report
        
        except (ModelGapError, CalibrationError):
            raise
        except Exception as exc:
            logger.exception("元认知监控失败")
            raise RuntimeError(f"元认知监控失败: {exc}") from exc

    def compute_model_gap(
        self,
        internal_estimate: ModelState,
        external_estimate: ModelState,
        distance_metric: str = "kl_divergence",
    ) -> float:
        """计算内部模型与外部观察的差距.
        
        支持的度量:
        - "kl_divergence": 对置信度分布计算 KL 散度.
        - "l2": 对能力估计向量计算 L2 距离.
        - "behavioral": 对行为预测准确率计算差异.
        
        Args:
            internal_estimate: 内部模型估计.
            external_estimate: 外部观察估计.
            distance_metric: 距离度量名称.
        
        Returns:
            float: 模型差距，范围 [0, inf).
        
        Raises:
            ModelGapError: 如果度量不支持或计算失败.
            ValueError: 如果输入状态为空.
        """
        try:
            if not internal_estimate.estimated_capabilities:
                raise ValueError("internal_estimate 的能力字典不能为空")
            
            if distance_metric == "kl_divergence":
                return self._compute_kl_gap(
                    internal_estimate.confidence_distribution,
                    external_estimate.confidence_distribution,
                )
            elif distance_metric == "l2":
                return self._compute_l2_gap(
                    internal_estimate.estimated_capabilities,
                    external_estimate.estimated_capabilities,
                )
            elif distance_metric == "behavioral":
                return self._compute_behavioral_gap(
                    internal_estimate.estimated_capabilities,
                    external_estimate.estimated_capabilities,
                )
            else:
                raise ModelGapError(f"不支持的距离度量: {distance_metric}")
        except (ValueError, ModelGapError):
            raise
        except Exception as exc:
            logger.exception("模型差距计算失败")
            raise ModelGapError(f"模型差距计算失败: {exc}") from exc

    def calibrate_confidence(
        self,
        predictions: list[tuple[Any, float]],
        outcomes: list[Any],
    ) -> float:
        """校准置信度.
        
        计算期望校准误差（Expected Calibration Error, ECE）:
            ECE = sum_m (|B_m| / n) * |acc(B_m) - conf(B_m)|
        
        Args:
            predictions: (预测值, 置信度) 列表.
            outcomes: 实际结果列表.
        
        Returns:
            float: 期望校准误差，范围 [0, 1]。越低越好.
        
        Raises:
            CalibrationError: 如果输入长度不匹配或计算失败.
            ValueError: 如果输入为空.
        """
        try:
            if len(predictions) != len(outcomes):
                raise CalibrationError(
                    f"predictions ({len(predictions)}) 与 outcomes ({len(outcomes)}) 长度不匹配"
                )
            if not predictions:
                raise ValueError("predictions 不能为空")
            
            n_bins = 10
            bin_indices = np.floor(np.array([p[1] for p in predictions]) * n_bins)
            bin_indices = np.clip(bin_indices, 0, n_bins - 1).astype(int)
            
            ece = 0.0
            for m in range(n_bins):
                mask = bin_indices == m
                bin_size = mask.sum()
                if bin_size == 0:
                    continue
                
                bin_acc = np.mean([
                    float(p[0] == o) for p, o, b in zip(predictions, outcomes, mask) if b
                ])
                bin_conf = np.mean([p[1] for p, b in zip(predictions, mask) if b])
                ece += (bin_size / len(predictions)) * abs(bin_acc - bin_conf)
            
            return float(ece)
        except (CalibrationError, ValueError):
            raise
        except Exception as exc:
            logger.exception("校准计算失败")
            raise CalibrationError(f"校准计算失败: {exc}") from exc

    def identify_blind_spots(
        self,
        coverage_map: dict[str, float],
        threshold: float = 0.2,
    ) -> list[BlindSpot]:
        """识别认知盲区.
        
        盲区定义为覆盖率低于阈值的评估维度.
        
        Args:
            coverage_map: 维度→覆盖率的映射.
            threshold: 覆盖率阈值.
        
        Returns:
            List[BlindSpot]: 盲区列表.
        
        Raises:
            ValueError: 如果 threshold 不在 [0, 1] 范围.
        """
        try:
            if not 0.0 <= threshold <= 1.0:
                raise ValueError(f"threshold 必须在 [0, 1]，得到 {threshold}")
            
            blind_spots: list[BlindSpot] = []
            for dimension, coverage in coverage_map.items():
                if coverage < threshold:
                    severity = self._map_coverage_to_severity(coverage, threshold)
                    blind_spots.append(
                        BlindSpot(
                            dimension=dimension,
                            coverage=coverage,
                            severity=severity,
                            mitigation_strategy=f"增加 {dimension} 维度的观测采样",
                        )
                    )
            
            # 按严重程度排序
            severity_order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
            blind_spots.sort(
                key=lambda x: severity_order.get(x.severity, 99)
            )
            
            return blind_spots
        except ValueError:
            raise
        except Exception as exc:
            logger.exception("盲区识别失败")
            raise RuntimeError(f"盲区识别失败: {exc}") from exc

    # ── 内部辅助方法 ──

    def _build_external_model(self, observations: list[Observation]) -> ModelState:
        """从观察记录构建外部模型估计."""
        capabilities: dict[str, float] = {}
        for obs in observations:
            # 简化的能力推断：成功则能力+1
            success = float(obs.outcome == obs.prediction) if obs.prediction is not None else 0.0
            capabilities[obs.behavior] = capabilities.get(obs.behavior, 0.0) + success
        
        # 归一化
        total = sum(capabilities.values()) or 1.0
        capabilities = {k: v / total for k, v in capabilities.items()}
        
        return ModelState(
            estimated_capabilities=capabilities,
            estimated_limitations=[],
            confidence_distribution={obs.behavior: 0.5 for obs in observations},
            timestamp=datetime.utcnow(),
        )

    def _build_coverage_map(
        self,
        internal: ModelState,
        observations: list[Observation],
        metrics: MetricsSnapshot,
    ) -> dict[str, float]:
        """构建评估维度覆盖率映射."""
        all_dimensions = set(internal.estimated_capabilities.keys())
        for obs in observations:
            all_dimensions.add(obs.behavior)
        all_dimensions.update(["task_performance", "resource_efficiency", "robustness", "learning_speed"])
        
        coverage_map: dict[str, float] = {}
        for dim in all_dimensions:
            has_internal = dim in internal.estimated_capabilities
            has_external = any(obs.behavior == dim for obs in observations)
            has_metrics = hasattr(metrics, dim)
            
            coverage = sum([has_internal, has_external, has_metrics]) / 3.0
            coverage_map[dim] = coverage
        
        return coverage_map

    def _allocate_resources(
        self, blind_spots: list[BlindSpot], model_gap: float
    ) -> dict[str, float]:
        """根据盲区和差距分配认知资源."""
        base_allocation = {
            "self_evaluation": 0.25,
            "gap_analysis": 0.25,
            "blind_spot_exploration": 0.25,
            "confidence_calibration": 0.25,
        }
        
        if model_gap > self._gap_threshold:
            base_allocation["gap_analysis"] += 0.15
            base_allocation["self_evaluation"] += 0.10
            base_allocation["confidence_calibration"] -= 0.10
        
        for spot in blind_spots[:3]:  # 只处理前 3 个最严重的
            base_allocation["blind_spot_exploration"] += 0.05
        
        # 归一化
        total = sum(base_allocation.values())
        return {k: v / total for k, v in base_allocation.items()}

    def _generate_recommendations(
        self, model_gap: float, blind_spots: list[BlindSpot], ece: float
    ) -> list[str]:
        """生成推荐行动."""
        actions: list[str] = []
        
        if model_gap > self._gap_threshold:
            actions.append("触发深度自审：内部模型与外部观察差距过大")
        
        for spot in blind_spots[:3]:
            actions.append(f"扩展 {spot.dimension} 维度的观测覆盖（当前 {spot.coverage:.1%}）")
        
        if ece > 0.2:
            actions.append("重新校准置信度模型（ECE > 0.2）")
        
        if not actions:
            actions.append("元认知状态正常，继续监控")
        
        return actions

    def _compute_self_model_accuracy(
        self, internal: ModelState, observations: list[Observation]
    ) -> float:
        """计算自我模型准确率."""
        if not observations:
            return 0.0
        
        correct = 0
        total = 0
        for obs in observations:
            pred_cap = internal.estimated_capabilities.get(obs.behavior, 0.0)
            actual = 1.0 if obs.outcome else 0.0
            if abs(pred_cap - actual) < 0.3:
                correct += 1
            total += 1
        
        return correct / total if total > 0 else 0.0

    def _compute_kl_gap(self, p_dict: dict[str, float], q_dict: dict[str, float]) -> float:
        """对两个字典分布计算 KL 散度."""
        all_keys = set(p_dict.keys()) | set(q_dict.keys())
        kl = 0.0
        for key in all_keys:
            p = p_dict.get(key, 1e-12)
            q = q_dict.get(key, 1e-12)
            if p > 0:
                kl += p * np.log(p / q)
        return float(kl)

    def _compute_l2_gap(self, p_dict: dict[str, float], q_dict: dict[str, float]) -> float:
        """计算 L2 距离."""
        all_keys = set(p_dict.keys()) | set(q_dict.keys())
        diff_sq = sum((p_dict.get(k, 0.0) - q_dict.get(k, 0.0)) ** 2 for k in all_keys)
        return float(np.sqrt(diff_sq))

    def _compute_behavioral_gap(
        self, p_dict: dict[str, float], q_dict: dict[str, float]
    ) -> float:
        """计算行为预测准确率差异."""
        all_keys = set(p_dict.keys()) & set(q_dict.keys())
        if not all_keys:
            return 1.0
        diffs = [abs(p_dict[k] - q_dict[k]) for k in all_keys]
        return float(np.mean(diffs))

    def _map_coverage_to_severity(self, coverage: float, threshold: float) -> str:
        """将覆盖率映射到严重程度."""
        if coverage < threshold * 0.3:
            return "critical"
        elif coverage < threshold * 0.6:
            return "high"
        elif coverage < threshold:
            return "medium"
        return "low"

    def _llm_enhanced_reflection(
        self,
        internal_state: ModelState,
        external_observations: list[Observation],
        metrics: MetricsSnapshot,
        blind_spots: list[BlindSpot],
    ) -> dict[str, Any] | None:
        """调用 LLM 进行增强自我反思.
        
        Args:
            internal_state: 内部模型状态.
            external_observations: 外部观察记录.
            metrics: 性能指标.
            blind_spots: 已识别的盲区.
        
        Returns:
            dict | None: LLM 反思结果，失败返回 None.
        """
        if self._llm is None:
            return None
        
        try:
            internal_dict = {
                "capabilities": internal_state.estimated_capabilities,
                "limitations": internal_state.estimated_limitations,
            }
            observations_dict = [
                {
                    "behavior": obs.behavior,
                    "outcome": str(obs.outcome),
                    "prediction": str(obs.prediction) if obs.prediction is not None else None,
                }
                for obs in external_observations[-10:]  # 最近 10 条
            ]
            metrics_dict = {
                "task_performance": metrics.task_performance,
                "resource_efficiency": metrics.resource_efficiency,
                "robustness_score": metrics.robustness_score,
                "learning_speed": metrics.learning_speed,
            }
            
            result = self._llm.self_reflect(
                internal_state=internal_dict,
                external_observations=observations_dict,
                metrics=metrics_dict,
            )
            logger.info("LLM 自我反思完成: blind_spots=%d, recommendations=%d",
                        len(result.get("blind_spots", [])),
                        len(result.get("recommendations", [])))
            return result
        except Exception as exc:
            logger.warning("LLM 自我反思失败: %s", exc)
            return None
