# tests/integration/test_full_rsi_loop.py

import pytest
import numpy as np
from src.core.emergence_detector import EmergenceDetector, CoarseGrainingPolicy
from src.core.recursive_improver import RecursiveImprover, GapAnalysis, ImprovementBudget
from src.core.safety_guardian import SafetyGuardian, HardConstraint
from src.graph.dag import DAG


class TestFullRSILoop:
    """完整递归自我改进循环集成测试."""

    def test_rsi_loop_with_safety(self) -> None:
        """测试带安全检查的完整 RSI 循环组件初始化."""
        # 初始化 DAG
        dag = DAG()
        dag.add_node("perception_1")
        dag.add_node("cognition_1")
        dag.add_edge("perception_1", "cognition_1")

        # 初始化涌现检测器
        detector = EmergenceDetector(
            system_graph=dag,
            coarse_graining_policy=CoarseGrainingPolicy(partitions=[[0], [1]]),
            sampling_rate=10,
            history_buffer_size=50,
        )

        # 初始化安全守护器
        guardian = SafetyGuardian(
            hard_constraints=[],
            soft_constraints=[],
            value_alignment_model=None,  # type: ignore
            reflective_stability_checker=None,  # type: ignore
            modification_depth_policy=None,  # type: ignore
        )

        # 初始化递归改进器
        improver = RecursiveImprover(
            system_state_manager=None,  # type: ignore
            safety_validator=guardian,
            modification_registry=None,  # type: ignore
            max_modification_depth=2,
        )

        # 验证 EI 计算正常
        T = np.array([[0.9, 0.1], [0.2, 0.8]], dtype=np.float64)
        ei_micro, _ = detector.compute_ei(T, macro_partition=None)
        assert ei_micro >= 0.0

    def test_rsi_loop_self_modify_l1(self) -> None:
        """测试 L1 参数级自修改流程."""
        guardian = SafetyGuardian(
            hard_constraints=[],
            soft_constraints=[],
            value_alignment_model=None,  # type: ignore
            reflective_stability_checker=None,  # type: ignore
            modification_depth_policy=None,  # type: ignore
        )
        improver = RecursiveImprover(
            system_state_manager=None,  # type: ignore
            safety_validator=guardian,
            modification_registry=None,  # type: ignore
            max_modification_depth=2,
        )
        result = improver.self_modify(
            target="test_param",
            scope=__import__("src.types", fromlist=["ModificationScope"]).ModificationScope.L1_PARAMETER,
        )
        # 没有 state_manager 的情况下会返回失败，但不应抛出异常
        assert isinstance(result.snapshot_id, str)

    def test_rsi_loop_emergence_detection(self) -> None:
        """测试从系统状态到涌现报告的端到端检测."""
        detector = EmergenceDetector(
            system_graph=None,  # type: ignore
            coarse_graining_policy=CoarseGrainingPolicy(partitions=[]),
            sampling_rate=10,
            history_buffer_size=200,
        )

        # 填充缓冲区
        for i in range(200):
            state = {"n1": float(i % 10) / 10.0, "n2": float((i + 1) % 10) / 10.0}
            detector._state_buffer.append(detector._extract_micro_state(state))

        # 构建转移矩阵
        transition_matrix = detector._build_transition_matrix(detector._state_buffer)
        assert transition_matrix.ndim == 2
        assert transition_matrix.shape[0] == transition_matrix.shape[1]
