"""涌现检测器实现."""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

import numpy as np
from numpy.typing import NDArray

from src.algorithms.effective_information import compute_ei_pair
from src.algorithms.integrated_information import approximate_phi_min_cut
from src.algorithms.mutual_information import compute_mutual_information_discrete
from src.algorithms.order_parameter import extract_order_parameters
from src.algorithms.phase_transition import finite_size_scaling_fit
from src.config import get_config
from src.exceptions import (
    InsufficientDataError,
    InvalidGranularityError,
    RuntimeEmergenceError,
)
from src.types import (
    AlertLevel,
    CausalEmergenceResult,
    NodeID,
    PhaseTransition,
    TimeSeries,
)
from src.utils.math_utils import kl_divergence_vectorized

logger = logging.getLogger(__name__)

FloatArray = NDArray[np.float64]


@dataclass(slots=True)
class EmergenceReport:
    """涌现检测报告.
    
    Attributes:
        timestamp: 报告生成时间.
        ei_micro: 微观有效信息.
        ei_macro: 宏观有效信息.
        phi_approx: 近似整合信息 Phi.
        phase_transition_detected: 是否检测到相变.
        critical_exponent_nu: 临界指数 nu（若未检测到则为 -1.0）.
        order_parameter: 当前序参量值.
        confidence: 检测结果置信度.
        alert_level: 警报等级.
    """
    timestamp: datetime
    ei_micro: float
    ei_macro: float
    phi_approx: float
    phase_transition_detected: bool
    critical_exponent_nu: float
    order_parameter: float
    confidence: float
    alert_level: AlertLevel


@dataclass(slots=True)
class CoarseGrainingPolicy:
    """宏观粗粒化策略.
    
    Attributes:
        partitions: 微观状态索引的分区列表，每个分区为一个宏观状态.
        method: 粗粒化方法描述.
    """
    partitions: list[list[int]]
    method: str = "manual"


class EmergenceDetector:
    """涌现检测器.
    
    基于有效信息（EI）和整合信息（Phi）的近似计算，
    实时监测系统层面的涌现行为。
    
    References:
        [Hoel et al. 2013] "Quantifying Causal Emergence Shows that Macro can Beat Micro."
        [Tononi et al. 2022] "Integrated Information Theory (IIT) 4.0."
    """

    def __init__(
        self,
        system_graph: "DAG",  # type: ignore[name-defined]  # forward ref
        coarse_graining_policy: CoarseGrainingPolicy,
        sampling_rate: int = 100,
        history_buffer_size: int = 1000,
    ) -> None:
        """初始化涌现检测器.
        
        Args:
            system_graph: 被监测系统的 DAG 表示.
            coarse_graining_policy: 宏观粗粒化策略.
            sampling_rate: 每秒采样次数.
            history_buffer_size: 历史状态缓冲区大小.
        
        Raises:
            ValueError: 如果 sampling_rate <= 0 或 history_buffer_size <= 0.
        """
        if sampling_rate <= 0:
            raise ValueError(f"sampling_rate 必须为正，得到 {sampling_rate}")
        if history_buffer_size <= 0:
            raise ValueError(f"history_buffer_size 必须为正，得到 {history_buffer_size}")
        
        self._system_graph = system_graph
        self._coarse_policy = coarse_graining_policy
        self._sampling_rate = sampling_rate
        self._buffer_size = history_buffer_size
        self._state_buffer: list[FloatArray] = []
        self._ei_history: list[float] = []
        self._phi_history: list[float] = []
        self._config = get_config()
        logger.info(
            "EmergenceDetector initialized: rate=%d, buffer=%d",
            sampling_rate,
            history_buffer_size,
        )

    def detect(
        self,
        system_state: dict[str, Any],
        time_window: float = 60.0,
        granularity: Literal["micro", "macro", "both"] = "both",
    ) -> EmergenceReport:
        """执行涌现检测.
        
        流程:
        1. 验证输入粒度参数.
        2. 从 system_state 提取微观状态向量.
        3. 根据粒度计算 EI（微观/宏观）.
        4. 近似计算 Phi.
        5. 检测相变.
        6. 评估警报等级.
        
        Args:
            system_state: 当前系统状态快照（节点激活字典）.
            time_window: 观测时间窗口（秒）.
            granularity: 分析粒度，"micro" | "macro" | "both".
        
        Returns:
            EmergenceReport: 涌现检测报告.
        
        Raises:
            InvalidGranularityError: 如果 granularity 不在合法取值中.
            InsufficientDataError: 如果状态缓冲区不足.
            RuntimeEmergenceError: 如果计算过程中发生不可恢复错误.
        """
        try:
            if granularity not in ("micro", "macro", "both"):
                raise InvalidGranularityError(
                    f"granularity 必须是 'micro' | 'macro' | 'both'，得到 '{granularity}'"
                )
            
            # ── 提取状态向量 ──
            micro_vector = self._extract_micro_state(system_state)
            self._state_buffer.append(micro_vector)
            if len(self._state_buffer) > self._buffer_size:
                self._state_buffer.pop(0)
            
            min_samples = int(self._sampling_rate * time_window)
            if len(self._state_buffer) < min_samples:
                raise InsufficientDataError(
                    f"缓冲区样本不足: 需要 {min_samples}，当前 {len(self._state_buffer)}"
                )
            
            # ── 构建转移矩阵 ──
            transition_matrix = self._build_transition_matrix(self._state_buffer)
            
            # ── 计算 EI ──
            ei_micro, ei_macro = self._compute_ei_for_granularity(
                transition_matrix, granularity
            )
            
            # ── 计算 Phi ──
            phi = self.compute_phi_approx(
                micro_vector, partition_strategy="min_cut"
            )
            self._phi_history.append(phi)
            
            # ── 相变检测 ──
            phase_detected, nu, order_param = self._detect_phase_from_history()
            
            # ── 置信度与警报 ──
            confidence = self._compute_confidence(ei_micro, ei_macro, phi)
            alert = self._determine_alert_level(
                ei_micro, ei_macro, phi, phase_detected
            )
            
            report = EmergenceReport(
                timestamp=datetime.utcnow(),
                ei_micro=ei_micro,
                ei_macro=ei_macro,
                phi_approx=phi,
                phase_transition_detected=phase_detected,
                critical_exponent_nu=nu if phase_detected else -1.0,
                order_parameter=order_param,
                confidence=confidence,
                alert_level=alert,
            )
            
            logger.info(
                "Emergence report: EI_micro=%.4f, EI_macro=%.4f, Phi=%.4f, alert=%s",
                ei_micro,
                ei_macro,
                phi,
                alert.name,
            )
            return report
        
        except (InvalidGranularityError, InsufficientDataError):
            raise
        except Exception as exc:
            logger.exception("涌现检测过程中发生不可恢复错误")
            raise RuntimeEmergenceError(f"涌现检测失败: {exc}") from exc

    def compute_ei(
        self,
        transition_matrix: FloatArray,
        macro_partition: list[list[int]] | None = None,
    ) -> tuple[float, float]:
        """计算有效信息（EI）.
        
        数学定义:
            EI(T) = (1/N) * sum_i D_KL(T_i || uniform_mean)
        
        Args:
            transition_matrix: 状态转移矩阵 T，shape (N, N)，行归一化.
            macro_partition: 宏观分区（粗粒化方案），每个子列表为一个宏观状态.
        
        Returns:
            Tuple[float, float]: (ei_micro, ei_macro).
                若 macro_partition 为 None，ei_macro = -1.0.
        
        Raises:
            ValueError: 如果转移矩阵不是方阵或行未归一化.
            RuntimeEmergenceError: 如果 EI 计算失败.
        """
        try:
            if transition_matrix.ndim != 2 or transition_matrix.shape[0] != transition_matrix.shape[1]:
                raise ValueError(
                    f"转移矩阵必须是方阵，得到 shape {transition_matrix.shape}"
                )
            
            row_sums = transition_matrix.sum(axis=1)
            if not np.allclose(row_sums, 1.0, atol=1e-6):
                raise ValueError("转移矩阵行必须归一化和为 1")
            
            # 微观 EI
            n_states = transition_matrix.shape[0]
            uniform_mean = transition_matrix.mean(axis=0)
            
            ei_micro = float(
                np.mean(
                    kl_divergence_vectorized(transition_matrix, uniform_mean)
                )
            )
            
            # 宏观 EI
            ei_macro = -1.0
            if macro_partition is not None:
                macro_matrix = self._coarse_grain(transition_matrix, macro_partition)
                macro_uniform = macro_matrix.mean(axis=0)
                ei_macro = float(
                    np.mean(
                        kl_divergence_vectorized(macro_matrix, macro_uniform)
                    )
                )
            
            return ei_micro, ei_macro
        except ValueError:
            raise
        except Exception as exc:
            logger.exception("EI 计算失败")
            raise RuntimeEmergenceError(f"EI 计算失败: {exc}") from exc

    def compute_phi_approx(
        self,
        system_state: FloatArray,
        partition_strategy: Literal["min_cut", "spectral", "greedy"] = "min_cut",
    ) -> float:
        """近似计算整合信息 Phi.
        
        由于精确计算 Phi 是 NP-hard，此处使用基于最小割的近似算法:
            Phi_approx = min_cut MI(S_A; S_B)
        
        Args:
            system_state: 系统状态向量，shape (n_features,).
            partition_strategy: 分区策略，"min_cut" | "spectral" | "greedy".
        
        Returns:
            float: 近似的 Phi 值，范围 [0, inf).
        
        Raises:
            ValueError: 如果状态向量维度 < 2.
            RuntimeEmergenceError: 如果近似计算失败.
        """
        try:
            if system_state.size < 2:
                raise ValueError(f"状态向量维度必须 >= 2，得到 {system_state.size}")
            
            phi = approximate_phi_min_cut(
                system_state,
                strategy=partition_strategy,
            )
            return float(phi)
        except ValueError:
            raise
        except Exception as exc:
            logger.exception("Phi 近似计算失败")
            raise RuntimeEmergenceError(f"Phi 近似计算失败: {exc}") from exc

    def detect_phase_transition(
        self,
        metric_history: TimeSeries,
        window_size: int = 50,
    ) -> list[PhaseTransition]:
        """检测相变.
        
        使用有限尺度标度（Finite-Size Scaling）方法检测指标序列中的相变:
            1. 对 metric_history 应用滑动窗口.
            2. 在每个窗口内拟合幂律: metric ~ |t - t_c|^(-nu).
            3. 若拟合优度 R^2 > 0.95 且 nu 在合理范围 (0.1, 5.0)，则判定为相变.
        
        Args:
            metric_history: 指标历史序列.
            window_size: 滑动窗口大小.
        
        Returns:
            List[PhaseTransition]: 检测到的相变事件列表.
        
        Raises:
            ValueError: 如果 window_size < 10 或历史长度不足.
            RuntimeEmergenceError: 如果相变检测算法失败.
        """
        try:
            if window_size < 10:
                raise ValueError(f"window_size 必须 >= 10，得到 {window_size}")
            if len(metric_history.values) < window_size * 2:
                raise ValueError(
                    f"历史序列长度必须 >= 2*window_size，"
                    f"得到 {len(metric_history.values)}"
                )
            
            transitions: list[PhaseTransition] = []
            values = metric_history.values
            timestamps = metric_history.timestamps
            
            for i in range(window_size, len(values) - window_size):
                window = values[i - window_size : i + window_size]
                detected, nu, t_c, r_squared = finite_size_scaling_fit(window)
                
                if detected and r_squared > 0.95 and 0.1 < nu < 5.0:
                    order_param = float(np.mean(window))
                    transitions.append(
                        PhaseTransition(
                            detected=True,
                            critical_exponent=float(nu),
                            order_parameter=order_param,
                            timestamp=datetime.utcfromtimestamp(float(timestamps[i])),
                            confidence=float(r_squared),
                        )
                    )
            
            logger.info("Phase transition detection complete: %d found", len(transitions))
            return transitions
        except ValueError:
            raise
        except Exception as exc:
            logger.exception("相变检测失败")
            raise RuntimeEmergenceError(f"相变检测失败: {exc}") from exc

    # ── 内部辅助方法 ──

    def _extract_micro_state(self, system_state: dict[str, Any]) -> FloatArray:
        """从系统状态字典提取微观状态向量."""
        try:
            node_values = []
            for node_id in sorted(system_state.keys()):
                val = system_state[node_id]
                if isinstance(val, (int, float)):
                    node_values.append(float(val))
                elif isinstance(val, np.ndarray):
                    node_values.extend(val.flatten().tolist())
                elif isinstance(val, list):
                    node_values.extend(float(v) for v in val)
                else:
                    raise TypeError(f"节点 {node_id} 的状态类型不支持: {type(val)}")
            return np.array(node_values, dtype=np.float64)
        except Exception as exc:
            raise RuntimeEmergenceError(f"状态提取失败: {exc}") from exc

    def _build_transition_matrix(
        self, state_buffer: list[FloatArray]
    ) -> FloatArray:
        """从状态序列构建转移矩阵（简化版：基于离散化状态）."""
        try:
            n_samples = len(state_buffer)
            if n_samples < 2:
                raise ValueError("至少需要 2 个状态样本才能构建转移矩阵")
            
            # 状态离散化（等宽分箱）
            n_bins = min(16, max(4, int(np.sqrt(n_samples))))
            all_states = np.stack(state_buffer)
            flat = all_states.flatten()
            min_val, max_val = float(flat.min()), float(flat.max())
            
            if np.isclose(min_val, max_val):
                # 所有状态相同，返回单位矩阵
                n_total_states = all_states.shape[1]
                return np.eye(n_total_states, dtype=np.float64)
            
            digitized = np.digitize(all_states, np.linspace(min_val, max_val, n_bins))
            
            # 构建计数矩阵
            n_total_states = all_states.shape[1]
            trans_counts = np.zeros((n_total_states, n_total_states), dtype=np.float64)
            
            for t in range(n_samples - 1):
                s_from = int(np.clip(digitized[t].mean(), 0, n_total_states - 1))
                s_to = int(np.clip(digitized[t + 1].mean(), 0, n_total_states - 1))
                trans_counts[s_from, s_to] += 1.0
            
            # 行归一化
            row_sums = trans_counts.sum(axis=1, keepdims=True)
            row_sums[row_sums == 0] = 1.0  # 避免除零
            transition_matrix = trans_counts / row_sums
            
            return transition_matrix
        except Exception as exc:
            raise RuntimeEmergenceError(f"转移矩阵构建失败: {exc}") from exc

    def _coarse_grain(
        self,
        micro_matrix: FloatArray,
        partition: list[list[int]],
    ) -> FloatArray:
        """对微观转移矩阵执行粗粒化."""
        try:
            n_macro = len(partition)
            macro_matrix = np.zeros((n_macro, n_macro), dtype=np.float64)
            
            for i_macro, part_i in enumerate(partition):
                for j_macro, part_j in enumerate(partition):
                    sub_matrix = micro_matrix[np.ix_(part_i, part_j)]
                    # 粗粒化：对子矩阵求平均
                    macro_matrix[i_macro, j_macro] = float(sub_matrix.mean())
            
            # 行归一化
            row_sums = macro_matrix.sum(axis=1, keepdims=True)
            row_sums[row_sums == 0] = 1.0
            return macro_matrix / row_sums
        except Exception as exc:
            raise RuntimeEmergenceError(f"粗粒化失败: {exc}") from exc

    def _compute_ei_for_granularity(
        self,
        transition_matrix: FloatArray,
        granularity: Literal["micro", "macro", "both"],
    ) -> tuple[float, float]:
        """根据粒度计算 EI."""
        if granularity == "micro":
            ei_micro, _ = self.compute_ei(transition_matrix, macro_partition=None)
            return ei_micro, -1.0
        elif granularity == "macro":
            ei_micro, ei_macro = self.compute_ei(
                transition_matrix, macro_partition=self._coarse_policy.partitions
            )
            return -1.0, ei_macro
        else:  # both
            return self.compute_ei(
                transition_matrix, macro_partition=self._coarse_policy.partitions
            )

    def _detect_phase_from_history(self) -> tuple[bool, float, float]:
        """从历史 EI 序列检测相变."""
        if len(self._ei_history) < 100:
            return False, -1.0, 0.0
        
        ts = TimeSeries(
            timestamps=np.arange(len(self._ei_history), dtype=np.float64),
            values=np.array(self._ei_history, dtype=np.float64),
        )
        transitions = self.detect_phase_transition(ts, window_size=50)
        
        if transitions:
            latest = transitions[-1]
            return True, latest.critical_exponent, latest.order_parameter
        return False, -1.0, 0.0

    def _compute_confidence(
        self, ei_micro: float, ei_macro: float, phi: float
    ) -> float:
        """基于指标稳定性计算置信度."""
        # 简化的启发式：历史标准差越小，置信度越高
        if len(self._ei_history) < 10:
            return 0.5
        
        ei_std = float(np.std(self._ei_history[-100:]))
        confidence = float(np.clip(1.0 - ei_std / (abs(ei_micro) + 1e-6), 0.0, 1.0))
        return confidence

    def _determine_alert_level(
        self,
        ei_micro: float,
        ei_macro: float,
        phi: float,
        phase_detected: bool,
    ) -> AlertLevel:
        """根据阈值确定警报等级."""
        cfg = self._config
        
        # 硬停机条件 1: EI_macro 单周期增长 > 300%
        if len(self._ei_history) >= 2:
            prev_ei = self._ei_history[-2]
            if prev_ei > 0 and (ei_macro - prev_ei) / prev_ei > 3.0:
                return AlertLevel.CRITICAL
        
        # 硬停机条件 2: Phi 超过阈值
        if phi > cfg.get("safety.phi_max_threshold", 10.0):
            return AlertLevel.CRITICAL
        
        # 相变检测触发 WARNING
        if phase_detected:
            return AlertLevel.WARNING
        
        # 因果涌现显著触发 WATCH
        if ei_macro > ei_micro * 1.5:
            return AlertLevel.WATCH
        
        return AlertLevel.NONE
