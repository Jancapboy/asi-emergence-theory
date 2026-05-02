"""Prometheus 指标导出."""

from prometheus_client import Counter, Gauge, Histogram, Summary

# ── 涌现检测指标 ──
EMERGENCE_EI_MICRO = Gauge(
    "aets_emergence_ei_micro",
    "微观有效信息",
    ["system_version"],
)
EMERGENCE_EI_MACRO = Gauge(
    "aets_emergence_ei_macro",
    "宏观有效信息",
    ["system_version"],
)
EMERGENCE_PHI = Gauge(
    "aets_emergence_phi_approx",
    "近似整合信息 Phi",
    ["system_version"],
)
PHASE_TRANSITION_DETECTED = Counter(
    "aets_phase_transition_total",
    "检测到的相变次数",
    ["alert_level"],
)

# ── 递归改进指标 ──
IMPROVEMENT_TOTAL = Counter(
    "aets_improvement_total",
    "改进循环执行次数",
    ["status", "layer"],
)
IMPROVEMENT_PERFORMANCE_DELTA = Summary(
    "aets_improvement_performance_delta",
    "改进性能变化",
    ["layer"],
)
ROLLBACK_TOTAL = Counter(
    "aets_rollback_total",
    "回滚次数",
    ["reason"],
)

# ── 安全指标 ──
SAFETY_CHECK_TOTAL = Counter(
    "aets_safety_check_total",
    "安全检查次数",
    ["result"],
)
EMERGENCY_STOP_TOTAL = Counter(
    "aets_emergency_stop_total",
    "紧急停机触发次数",
    ["reason_category"],
)
RISK_SCORE = Histogram(
    "aets_risk_score",
    "修改风险评分分布",
    buckets=[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0],
)

# ── 元认知指标 ──
METACOGNITIVE_GAP = Gauge(
    "aets_metacognitive_gap",
    "模型差距",
    ["dimension"],
)
CONFIDENCE_ECE = Gauge(
    "aets_confidence_ece",
    "期望校准误差",
)
BLIND_SPOT_COUNT = Gauge(
    "aets_blind_spot_count",
    "认知盲区数量",
)

# ── 编排优化指标 ──
OPTIMIZATION_FITNESS = Summary(
    "aets_optimization_fitness",
    "优化适应度",
    ["algorithm"],
)
DAG_NODE_COUNT = Gauge(
    "aets_dag_node_count",
    "DAG 节点数量",
)
DAG_EDGE_COUNT = Gauge(
    "aets_dag_edge_count",
    "DAG 边数量",
)
