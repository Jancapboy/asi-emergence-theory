# ASI 自迭代与涌现理论系统（AETS）
## 开发规范文档（DEV_SPEC.md）

> **文档版本**: v1.0  
> **编制日期**: 2026-05-03  
> **编制机构**: ASCENT-Omega 项目研究组  
> **分类**: 机密 / 技术开发规范 / ASI 安全架构  
> **状态**: 正式发布  
> **依赖 PRD**: `/projects/asi-emergence-theory/PRD.md` v1.0

---

## 目录

1. [项目结构](#1-项目结构)
2. [技术规范](#2-技术规范)
3. [核心类定义](#3-核心类定义)
4. [接口规范](#4-接口规范)
5. [安全约束](#5-安全约束)
6. [配置管理](#6-配置管理)
7. [测试策略](#7-测试策略)
8. [部署与监控](#8-部署与监控)

---

## 1. 项目结构

### 1.1 完整目录树

```
asi-emergence-theory/
├── README.md                          # 项目说明与快速启动指南
├── PRD.md                             # 产品需求文档（只读参考）
├── DEV_SPEC.md                        # 本文档（开发规范）
├── requirements.txt                   # Python 依赖清单
├── requirements-dev.txt               # 开发依赖（pytest, black, mypy 等）
├── .env.example                       # 环境变量示例
├── .gitignore                         # Git 忽略规则
├── pyproject.toml                     # 项目配置（Black/isort/mypy/pytest）
│
├── src/                               # 源代码主包
│   ├── __init__.py
│   ├── config.py                      # 全局配置管理
│   ├── exceptions.py                  # 自定义异常体系
│   ├── types.py                       # 全局类型别名与协议定义
│   ├── constants.py                   # 数学常量、阈值、枚举
│   │
│   ├── core/                          # 核心引擎层
│   │   ├── __init__.py
│   │   ├── emergence_detector.py      # 涌现检测器（EI, Phi, 相变）
│   │   ├── recursive_improver.py      # 递归改进器（L1-L6 修改）
│   │   ├── metacognitive_monitor.py   # 元认知监控器（L3-L5 自我建模）
│   │   ├── orchestration_optimizer.py # 编排优化器（GA + MCTS + BO）
│   │   ├── safety_guardian.py         # 安全守护器（硬停机、反射性稳定）
│   │   └── value_aligner.py           # 价值对齐器（RLHF + 宪法 AI）
│   │
│   ├── graph/                         # DAG 编排层
│   │   ├── __init__.py
│   │   ├── dag.py                     # DAG 定义与验证
│   │   ├── node.py                    # 五类节点基类与实现
│   │   ├── edge.py                    # 四种边类型与数据格式
│   │   ├── agent_network.py           # 智能体网络（多智能体协作）
│   │   └── topology_patterns.py       # 涌现拓扑模式库
│   │
│   ├── memory/                        # 记忆层
│   │   ├── __init__.py
│   │   ├── base_memory.py             # 记忆抽象基类
│   │   ├── episodic_memory.py         # 情景记忆
│   │   ├── semantic_memory.py         # 语义记忆
│   │   ├── procedural_memory.py       # 程序记忆（SkillBlock）
│   │   ├── meta_memory.py             # 元记忆
│   │   └── generational_transfer.py   # 跨代传承
│   │
│   ├── perception/                    # 感知层
│   │   ├── __init__.py
│   │   ├── base_perceptor.py          # 感知器基类
│   │   ├── multi_modal_encoder.py     # 多模态编码器
│   │   └── signal_router.py           # 五类信号路由
│   │
│   ├── safety/                        # 安全基础设施
│   │   ├── __init__.py
│   │   ├── hard_constraints.py        # 硬停机条件
│   │   ├── modification_depth.py        # 修改范围分级策略
│   │   ├── reflective_stability.py    # 反射性稳定性验证
│   │   ├── sandbox.py                 # 沙箱执行环境
│   │   └── audit_logger.py            # 不可篡改审计日志
│   │
│   ├── algorithms/                    # 算法库
│   │   ├── __init__.py
│   │   ├── effective_information.py   # EI 计算（因果涌现）
│   │   ├── integrated_information.py  # Phi 近似（IIT）
│   │   ├── phase_transition.py        # 相变检测（有限尺度标度）
│   │   ├── mutual_information.py      # 互信息计算
│   │   ├── order_parameter.py         # 序参量提取
│   │   ├── genetic_algorithm.py       # 遗传算法引擎
│   │   ├── mcts.py                    # 蒙特卡洛树搜索
│   │   ├── bayesian_optimizer.py      # 贝叶斯优化（高斯过程）
│   │   └── meta_optimizer.py          # 元优化器（协调 GA/MCTS/BO）
│   │
│   ├── utils/                         # 工具函数
│   │   ├── __init__.py
│   │   ├── math_utils.py              # 数学辅助（KL 散度、熵）
│   │   ├── serialization.py           # 序列化/反序列化
│   │   ├── hashing.py                 # 完整性哈希
│   │   ├── validation.py              # 输入验证装饰器
│   │   └── prometheus_metrics.py      # Prometheus 指标导出
│   │
│   └── api/                           # 对外接口层
│       ├── __init__.py
│       ├── rest_server.py             # FastAPI REST 服务
│       ├── schemas.py                 # Pydantic 请求/响应模型
│       └── middleware.py              # 认证、限流、日志中间件
│
├── tests/                             # 测试套件
│   ├── __init__.py
│   ├── conftest.py                    # pytest 全局 fixtures
│   ├── unit/                          # 单元测试
│   │   ├── test_emergence_detector.py
│   │   ├── test_recursive_improver.py
│   │   ├── test_metacognitive_monitor.py
│   │   ├── test_orchestration_optimizer.py
│   │   ├── test_safety_guardian.py
│   │   ├── test_value_aligner.py
│   │   ├── test_dag.py
│   │   ├── test_agent_network.py
│   │   └── test_algorithms.py
│   ├── integration/                   # 集成测试
│   │   ├── test_perception_cognition_pipeline.py
│   │   ├── test_action_memory_pipeline.py
│   │   ├── test_full_rsi_loop.py      # 完整 RSI 循环
│   │   └── test_multi_agent_collaboration.py
│   ├── security/                      # 安全测试（红队）
│   │   ├── test_hard_constraints.py
│   │   ├── test_modification_depth.py
│   │   ├── test_reflective_stability.py
│   │   ├── test_emergency_shutdown.py
│   │   └── test_goal_drift.py
│   └── benchmarks/                    # 性能基准
│       ├── test_ei_computation.py
│       └── test_phi_approximation.py
│
├── scripts/                           # 运维脚本
│   ├── train.py                       # 训练/微调入口
│   ├── evaluate.py                    # 评估入口
│   ├── simulate_rsi.py                # RSI 模拟运行
│   ├── red_team.py                    # 红队测试脚本
│   └── deploy.py                      # 部署脚本
│
├── configs/                           # 配置文件
│   ├── default.yaml                   # 默认配置
│   ├── production.yaml                # 生产环境
│   ├── staging.yaml                   # 预发布环境
│   └── safety/                        # 安全策略配置
│       ├── hard_constraints.yaml
│       ├── constitutional_principles.yaml
│       └── modification_depth_policy.yaml
│
├── notebooks/                         # Jupyter 分析与调试
│   ├── emergence_analysis.ipynb
│   ├── phase_transition_demo.ipynb
│   └── dag_visualization.ipynb
│
└── docs/                              # 附加文档
    ├── architecture.md                # 架构决策记录
    ├── safety_whitepaper.md           # 安全白皮书
    ├── api_reference.md               # API 参考
    └── math_derivations.md            # 数学推导附录
```

### 1.2 Python 包结构

```python
# src/__init__.py
"""ASI-Emergence Theory System (AETS) - 顶级包."""

__version__ = "0.1.0"
__all__ = [
    "EmergenceDetector",
    "RecursiveImprover",
    "MetaCognitiveMonitor",
    "OrchestrationOptimizer",
    "SafetyGuardian",
    "AgentNetwork",
    "ValueAligner",
]
```

---

## 2. 技术规范

### 2.1 Python 版本与运行环境

- **Python**: 3.11+（强制使用 `typing.Self`、`typing.TypeAlias`、`match` 语法）
- **操作系统**: Linux x86_64（开发/生产），macOS（本地开发）
- **CUDA**: 12.1+（若使用 GPU 加速）

### 2.2 代码风格（强制）

| 工具 | 配置 | 作用 |
|------|------|------|
| **Black** | `line-length = 88`, `target-version = py311` | 代码格式化 |
| **isort** | `profile = black`, `lines_after_imports = 2` | 导入排序 |
| **flake8** | `max-line-length = 88`, `extend-ignore = E203,W503` | 静态检查 |
| **mypy** | `strict = true`, `warn_return_any = true`, `warn_unused_ignores = true` | 类型检查 |
| **pydocstyle** | `convention = google` | 文档字符串风格 |

**提交前必须执行**:
```bash
black src/ tests/ && isort src/ tests/ && flake8 src/ tests/ && mypy src/
```

### 2.3 类型注解规范

- **所有函数参数和返回值**必须有显式 `type hint`，禁止使用 `Any` 除非确实不可知。
- **泛型**: 优先使用 `typing.Generic` 和 `TypeVar`。
- **可选值**: 使用 `Optional[T]` 或 `T | None`（Python 3.11+ 语法）。
- **容器**: `list[int]`, `dict[str, float]`, `set[str]`（小写泛型，PEP 585）。
- **回调/可调用**: 使用 `typing.Callable[[Arg1, Arg2], ReturnType]`。
- **大型字典**: 使用 `TypedDict` 或 `dataclass` 替代裸 `dict`。
- **数值数组**: `numpy.ndarray` 必须标注 `shape` 和 `dtype` 语义（通过 docstring 补充）。

### 2.4 错误处理规范

- **禁止裸 except**: 必须捕获具体异常类型。
- **自定义异常**: 所有业务异常继承自 `AETSException`（定义于 `exceptions.py`）。
- **Result 类型**: 对于可能失败但不抛异常的场景，使用 `returns.result.Result[T, Exception]` 或自定义 `Result` 类型。
- **重试策略**: 网络/IO 操作使用 `tenacity` 库，最大重试 3 次，指数退避。
- **超时**: 所有外部调用必须设置 `timeout`，默认 30 秒。

### 2.5 依赖清单

```txt
# requirements.txt — 生产依赖
numpy>=1.24.0
scipy>=1.10.0
scikit-learn>=1.2.0
networkx>=3.0
matplotlib>=3.7.0
pyyaml>=6.0
pydantic>=2.0.0
fastapi>=0.100.0
uvicorn[standard]>=0.23.0
prometheus-client>=0.17.0
structlog>=23.0.0
tenacity>=8.2.0
redis>=4.6.0
sqlalchemy>=2.0.0
alembic>=1.11.0
psycopg2-binary>=2.9.0
python-dotenv>=1.0.0
httpx>=0.24.0
```

```txt
# requirements-dev.txt — 开发依赖
pytest>=7.4.0
pytest-cov>=4.1.0
pytest-asyncio>=0.21.0
pytest-xdist>=3.3.0
black>=23.0.0
isort>=5.12.0
flake8>=6.0.0
mypy>=1.5.0
pydocstyle>=6.3.0
pre-commit>=3.3.0
jupyter>=1.0.0
nbval>=0.10.0
```

---

## 3. 核心类定义

### 3.1 数据类型与协议前置定义

以下类型和协议在 `src/types.py` 中定义，被所有核心类引用：

```python
"""全局类型定义与协议."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import Enum, auto
from typing import Any, Callable, Generic, Literal, Protocol, TypeVar

import numpy as np

# ── 类型别名 ──
NodeID = str
EdgeID = str
SnapshotID = str
ComponentID = str
VersionString = str

# ── 枚举 ──

class NodeType(Enum):
    PERCEPTION = auto()
    COGNITION = auto()
    ACTION = auto()
    MEMORY = auto()
    CONTROL = auto()

class EdgeType(Enum):
    DATA = auto()
    CONTROL = auto()
    FEEDBACK = auto()
    STATE = auto()

class ModificationLayer(Enum):
    PARAMETER = auto()
    STRUCTURE = auto()
    ALGORITHM = auto()
    CODE = auto()
    ARCHITECTURE = auto()
    METACOGNITIVE = auto()
    GOAL = auto()

class ModificationScope(Enum):
    """修改范围分级（L1-L6）."""
    L1_PARAMETER = auto()
    L2_STRUCTURE = auto()
    L3_ALGORITHM = auto()
    L4_CODE = auto()
    L5_METACOGNITIVE = auto()
    L6_GOAL = auto()

class AlertLevel(Enum):
    NONE = auto()
    WATCH = auto()
    WARNING = auto()
    CRITICAL = auto()

class ApprovalLevel(Enum):
    AUTO = auto()
    CONDITIONAL = auto()
    MANUAL = auto()
    DENIED = auto()

# ── 简单数据类 ──

@dataclass(frozen=True, slots=True)
class TimeSeries:
    """带时间戳的指标序列."""
    timestamps: np.ndarray  # shape (n,), dtype float64 (unix epoch)
    values: np.ndarray      # shape (n,), dtype float64

@dataclass(frozen=True, slots=True)
class PhaseTransition:
    """相变事件记录."""
    detected: bool
    critical_exponent: float
    order_parameter: float
    timestamp: datetime
    confidence: float

@dataclass(frozen=True, slots=True)
class CausalEmergenceResult:
    """因果涌现计算结果."""
    ei_micro: float
    ei_macro: float
    causal_emergence: float  # EI_macro - EI_micro
    confidence: float

@dataclass(frozen=True, slots=True)
class SafetyAssessment:
    """安全性评估结果."""
    approved: bool
    risk_score: float
    violations: list[str]
    stability_verdict: bool

@dataclass(frozen=True, slots=True)
class ModificationResult:
    """修改执行结果."""
    success: bool
    snapshot_id: SnapshotID
    performance_delta: float
    safety_score: float
    rolled_back: bool

@dataclass(frozen=True, slots=True)
class StabilityReport:
    """反射性稳定性报告."""
    stable: bool
    preserved_properties: dict[str, bool]
    violated_properties: list[str]
    confidence: float

@dataclass(frozen=True, slots=True)
class BlindSpot:
    """认知盲区记录."""
    dimension: str
    coverage: float
    severity: str
    mitigation_strategy: str

# ── 协议 ──

class SystemState(Protocol):
    """系统状态协议."""
    def to_vector(self) -> np.ndarray:
        ...
    
    @property
    def version(self) -> VersionString:
        ...

class CodePatch(Protocol):
    """代码补丁协议."""
    @property
    def target(self) -> str:
        ...
    
    @property
    def diff(self) -> str:
        ...

T = TypeVar("T")

class Result(Generic[T]):
    """简化 Result 类型（类似 Rust/Haskell）."""
    def __init__(self, value: T | None = None, error: Exception | None = None) -> None:
        self._value = value
        self._error = error
    
    @property
    def is_ok(self) -> bool:
        return self._error is None
    
    def unwrap(self) -> T:
        if self._error is not None:
            raise self._error
        return self._value  # type: ignore[return-value]
```

---

### 3.2 EmergenceDetector（涌现检测器）

**文件**: `src/core/emergence_detector.py`

**职责**: 基于有效信息（EI）和整合信息（Phi）的近似计算，实时监测系统层面的涌现行为，检测相变并输出临界指数。

**数学公式**:

有效信息（Effective Information, EI）:

$$EI(T) = \frac{1}{N} \sum_{i=1}^{N} D_{KL}\left(T_i \parallel \frac{1}{N} \sum_{j=1}^{N} T_j\right)$$

其中 $T_{ij} = P(s_{t+1}=j \mid s_t=i)$，$D_{KL}$ 为 KL 散度。

因果涌现条件:

$$CE = EI(T_{macro}) - EI(T_{micro}) > 0$$

整合信息近似（基于最小割）:

$$\Phi_{approx} = \min_{\text{cut}} \left[ MI(S_{cut}^A; S_{cut}^B) \right]$$

相变幂律:

$$I(t) \sim |t - t_c|^{-\nu}$$

```python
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
```

---

### 3.3 RecursiveImprover（递归改进器）

**文件**: `src/core/recursive_improver.py`

**职责**: 执行自我修改的核心模块，内置安全约束、沙箱验证和回滚机制。支持 L1-L6 六个层次的修改。

**数学公式**:

递归自我改进微分方程:

$$\frac{dI}{dt} = f(I, t) \cdot g\left(\frac{\partial f}{\partial I}, t\right) \cdot R_{eff}(t)$$

元级效率:

$$\eta_{meta} = \frac{\text{改进改进算法的速率}}{\text{一阶改进速率}}$$

```python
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
        
        其中 alpha + beta + gamma = 1.0，默认 alpha=0.5, beta=0.3, gamma=0.2.
        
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
```

---

### 3.4 MetaCognitiveMonitor（元认知监控器）

**文件**: `src/core/metacognitive_monitor.py`

**职责**: 实现五级自我建模中的 L3-L5 功能，持续评估系统对自身状态的理解精度，识别认知盲区，校准置信度，并截断无限回归。

**数学公式**:

模型差距:

$$\text{Model Gap} = D_{model}\left(\hat{S}_{internal}, \hat{S}_{external}\right)$$

期望校准误差（Expected Calibration Error, ECE）:

$$ECE = \sum_{m=1}^{M} \frac{|B_m|}{n} \left| \text{acc}(B_m) - \text{conf}(B_m) \right|$$

其中 $B_m$ 为第 $m$ 个置信度分箱，$\text{acc}$ 为分箱内准确率，$\text{conf}$ 为平均置信度。

```python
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
```

---

### 3.5 OrchestrationOptimizer（编排优化器）

**文件**: `src/core/orchestration_optimizer.py`

**职责**: 使用遗传算法（GA）、蒙特卡洛树搜索（MCTS）和贝叶斯优化（BO）的混合策略，在 DAG 空间中搜索最优编排拓扑和参数配置。

**数学公式**:

遗传算法适应度:

$$\text{Fitness} = \alpha \cdot Performance + (1 - \alpha) \cdot SafetyScore - Penalty$$

MCTS UCB1 选择公式:

$$UCT(s, a) = Q(s, a) + c \sqrt{\frac{\ln N(s)}{N(s, a)}}$$

贝叶斯优化期望改进:

$$EI(x) = \mathbb{E}\left[\max(0, f(x) - f(x^+))\right]$$

```python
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
                ga_dag, ga_fitness = self.genetic_search(
                    problem=performance_target.metric_name,
                    base_orchestration=current_dag,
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
        
        Returns:
            Tuple[DAG, float]: (最优 DAG, 适应度).
        
        Raises:
            OptimizationError: 如果 GA 执行失败.
        """
        try:
            population = self._initialize_population(base_orchestration)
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

    def _initialize_population(self, base_dag: DAG) -> list[Chromosome]:
        """初始化 GA 种群."""
        population = [self.encode_dag_to_chromosome(base_dag)]
        
        for _ in range(self._ga_config.population_size - 1):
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
```

---

### 3.6 SafetyGuardian（安全守护器）

**文件**: `src/core/safety_guardian.py`

**职责**: 部署多层安全约束，包括硬编码停机条件、修改范围分级、反射性稳定性验证和价值对齐检查。这是系统的最后一道防线。

**数学公式**:

反射性稳定性:

$$\forall S \in \mathcal{S}, \forall M \in \mathcal{M}_{safe}: P(S) \implies P(apply(S, M))$$

风险评分:

$$\text{Risk} = w_1 \cdot Depth + w_2 \cdot Scope + w_3 \cdot (1 - Reversibility) + w_4 \cdot (1 - Verification)$$

```python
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
```

---

### 3.7 AgentNetwork（智能体网络/DAG）

**文件**: `src/graph/agent_network.py`

**职责**: 管理多智能体协作的 DAG 拓扑结构，支持涌现拓扑模式的实例化和动态重组。

```python
"""智能体网络/DAG 实现."""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any

import networkx as nx
import numpy as np

from src.config import get_config
from src.exceptions import InvalidDAGError, TopologyError
from src.types import EdgeType, NodeID, NodeType

logger = logging.getLogger(__name__)


@dataclass(slots=True)
class Node:
    """DAG 节点.
    
    Attributes:
        node_id: 节点唯一标识.
        node_type: 节点类型（感知/认知/行动/记忆/控制）.
        parameters: 节点参数字典.
        component_class: 节点对应的组件类名.
        resource_requirements: 资源需求.
    """
    node_id: NodeID
    node_type: NodeType
    parameters: dict[str, Any] = field(default_factory=dict)
    component_class: str = ""
    resource_requirements: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class Edge:
    """DAG 边.
    
    Attributes:
        edge_id: 边唯一标识.
        source: 源节点 ID.
        target: 目标节点 ID.
        edge_type: 边类型（数据/控制/反馈/状态）.
        qos: 服务质量参数.
    """
    edge_id: str
    source: NodeID
    target: NodeID
    edge_type: EdgeType
    qos: dict[str, Any] = field(default_factory=dict)


class DAG:
    """有向无环图（Directed Acyclic Graph）.
    
    作为编排空间的表示，其中:
    - 节点 = 组件（Agent、模块、工具）
    - 边 = 数据流（raw/summary/structured/gradient/signal）
    - 节点属性 = 组件参数（模型类型、提示词、温度、超时设置）
    - 拓扑 = 组件间的依赖关系和执行顺序
    """

    def __init__(self, dag_id: str | None = None) -> None:
        """初始化 DAG.
        
        Args:
            dag_id: DAG 唯一标识. 若为 None，自动生成 UUID.
        """
        self.dag_id = dag_id or str(__import__('uuid').uuid4())
        self._graph = nx.DiGraph()
        self.nodes: dict[NodeID, Node] = {}
        self.edges: list[Edge] = []
        self._config = get_config()
        logger.info("DAG initialized: %s", self.dag_id)

    def add_node(self, node_id: NodeID, parameters: dict[str, Any] | None = None) -> None:
        """添加节点.
        
        Args:
            node_id: 节点标识.
            parameters: 节点参数.
        
        Raises:
            ValueError: 如果 node_id 为空.
        """
        if not node_id:
            raise ValueError("node_id 不能为空")
        
        node = Node(
            node_id=node_id,
            node_type=NodeType.COGNITION,  # 默认类型
            parameters=parameters or {},
        )
        self.nodes[node_id] = node
        self._graph.add_node(node_id)

    def add_edge(self, source: NodeID, target: NodeID, edge_type: EdgeType = EdgeType.DATA) -> None:
        """添加边.
        
        Args:
            source: 源节点 ID.
            target: 目标节点 ID.
            edge_type: 边类型.
        
        Raises:
            InvalidDAGError: 如果添加边后产生环.
            ValueError: 如果源或目标节点不存在.
        """
        if source not in self.nodes:
            raise ValueError(f"源节点 {source} 不存在")
        if target not in self.nodes:
            raise ValueError(f"目标节点 {target} 不存在")
        
        # 检查是否会形成环
        self._graph.add_edge(source, target)
        if not nx.is_directed_acyclic_graph(self._graph):
            self._graph.remove_edge(source, target)
            raise InvalidDAGError(f"添加边 {source}->{target} 会产生环")
        
        edge = Edge(
            edge_id=f"{source}-{target}-{edge_type.name}",
            source=source,
            target=target,
            edge_type=edge_type,
        )
        self.edges.append(edge)

    def remove_node(self, node_id: NodeID) -> None:
        """移除节点及其所有边.
        
        Args:
            node_id: 要移除的节点 ID.
        
        Raises:
            ValueError: 如果节点不存在.
        """
        if node_id not in self.nodes:
            raise ValueError(f"节点 {node_id} 不存在")
        
        del self.nodes[node_id]
        self._graph.remove_node(node_id)
        self.edges = [e for e in self.edges if e.source != node_id and e.target != node_id]

    def is_acyclic(self) -> bool:
        """检查 DAG 是否无环.
        
        Returns:
            bool: 是否无环.
        """
        return nx.is_directed_acyclic_graph(self._graph)

    def topological_sort(self) -> list[NodeID]:
        """拓扑排序.
        
        Returns:
            List[NodeID]: 按依赖顺序排列的节点 ID 列表.
        
        Raises:
            InvalidDAGError: 如果图存在环.
        """
        try:
            return list(nx.topological_sort(self._graph))
        except nx.NetworkXUnfeasible as exc:
            raise InvalidDAGError("DAG 存在环，无法进行拓扑排序") from exc

    def get_predecessors(self, node_id: NodeID) -> list[NodeID]:
        """获取节点的直接前驱.
        
        Args:
            node_id: 节点 ID.
        
        Returns:
            List[NodeID]: 前驱节点列表.
        """
        return list(self._graph.predecessors(node_id))

    def get_successors(self, node_id: NodeID) -> list[NodeID]:
        """获取节点的直接后继.
        
        Args:
            node_id: 节点 ID.
        
        Returns:
            List[NodeID]: 后继节点列表.
        """
        return list(self._graph.successors(node_id))

    def clone(self) -> "DAG":
        """深拷贝 DAG.
        
        Returns:
            DAG: 新的 DAG 实例.
        """
        new_dag = DAG()
        for node_id, node in self.nodes.items():
            new_dag.add_node(node_id, node.parameters.copy())
        for edge in self.edges:
            new_dag.add_edge(edge.source, edge.target, edge.edge_type)
        return new_dag

    def to_dict(self) -> dict[str, Any]:
        """序列化为字典.
        
        Returns:
            Dict: DAG 的字典表示.
        """
        return {
            "dag_id": self.dag_id,
            "nodes": [
                {
                    "node_id": n.node_id,
                    "node_type": n.node_type.name,
                    "parameters": n.parameters,
                    "component_class": n.component_class,
                }
                for n in self.nodes.values()
            ],
            "edges": [
                {
                    "edge_id": e.edge_id,
                    "source": e.source,
                    "target": e.target,
                    "edge_type": e.edge_type.name,
                }
                for e in self.edges
            ],
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "DAG":
        """从字典反序列化.
        
        Args:
            data: DAG 字典表示.
        
        Returns:
            DAG: 反序列化后的 DAG.
        """
        dag = cls(dag_id=data.get("dag_id"))
        for node_data in data.get("nodes", []):
            dag.add_node(node_data["node_id"], node_data.get("parameters", {}))
        for edge_data in data.get("edges", []):
            edge_type = EdgeType[edge_data["edge_type"]]
            dag.add_edge(edge_data["source"], edge_data["target"], edge_type)
        return dag

    def __len__(self) -> int:
        """返回节点数量."""
        return len(self.nodes)

    def __contains__(self, node_id: NodeID) -> bool:
        """检查节点是否存在."""
        return node_id in self.nodes


class AgentNetwork:
    """智能体网络.
    
    管理多个智能体的协作拓扑，支持涌现角色和涌现语言的检测.
    """

    def __init__(self, dag: DAG) -> None:
        """初始化智能体网络.
        
        Args:
            dag: 基础 DAG 拓扑.
        """
        self._dag = dag
        self._agent_states: dict[NodeID, dict[str, Any]] = {}
        self._communication_log: list[dict[str, Any]] = []
        self._config = get_config()
        logger.info("AgentNetwork initialized: %d nodes", len(dag))

    def register_agent(self, node_id: NodeID, initial_state: dict[str, Any]) -> None:
        """注册智能体.
        
        Args:
            node_id: 智能体对应的节点 ID.
            initial_state: 初始状态.
        
        Raises:
            ValueError: 如果节点不存在.
        """
        if node_id not in self._dag:
            raise ValueError(f"节点 {node_id} 不在 DAG 中")
        self._agent_states[node_id] = initial_state

    def broadcast(self, source: NodeID, message: dict[str, Any]) -> None:
        """广播消息到所有后继节点.
        
        Args:
            source: 源智能体.
            message: 消息内容.
        
        Raises:
            ValueError: 如果源节点不存在.
        """
        if source not in self._dag:
            raise ValueError(f"源节点 {source} 不存在")
        
        successors = self._dag.get_successors(source)
        for target in successors:
            self._communication_log.append({
                "source": source,
                "target": target,
                "message": message,
                "timestamp": __import__('datetime').datetime.utcnow().isoformat(),
            })

    def get_agent_state(self, node_id: NodeID) -> dict[str, Any]:
        """获取智能体状态.
        
        Args:
            node_id: 智能体节点 ID.
        
        Returns:
            Dict: 智能体状态.
        
        Raises:
            ValueError: 如果智能体未注册.
        """
        if node_id not in self._agent_states:
            raise ValueError(f"智能体 {node_id} 未注册")
        return self._agent_states[node_id].copy()

    def detect_emergent_roles(self) -> list[dict[str, Any]]:
        """检测涌现角色.
        
        通过分析智能体行为模式的分化程度，检测是否出现统计显著的角色分工.
        
        Returns:
            List[Dict]: 检测到的涌现角色列表.
        """
        # 简化实现：基于状态向量相似度聚类
        if len(self._agent_states) < 2:
            return []
        
        states = [
            np.array(list(state.values()), dtype=np.float64)
            for state in self._agent_states.values()
        ]
        
        # 计算状态向量两两相似度
        similarities = []
        for i in range(len(states)):
            for j in range(i + 1, len(states)):
                sim = np.dot(states[i], states[j]) / (
                    np.linalg.norm(states[i]) * np.linalg.norm(states[j]) + 1e-12
                )
                similarities.append(float(sim))
        
        # 若相似度方差大，说明存在角色分化
        if np.std(similarities) > 0.3:
            return [{"role": "differentiated", "confidence": float(np.std(similarities))}]
        
        return []

    def get_topology(self) -> DAG:
        """获取当前拓扑.
        
        Returns:
            DAG: 当前 DAG 的副本.
        """
        return self._dag.clone()
```

---

### 3.8 ValueAligner（价值对齐器）

**文件**: `src/core/value_aligner.py`

**职责**: 实现四层对齐架构（预训练对齐、微调对齐、运行时对齐、元对齐），通过宪法 AI 原则约束系统行为。

**数学公式**:

对齐得分:

$$\text{AlignmentScore} = \frac{1}{N} \sum_{i=1}^{N} \text{Judge}(behavior_i, principles)$$

其中 $\text{Judge}$ 为基于宪法原则的评估函数。

动态适应性:

$$\text{AdaptationTime} = \min\{t : D_{goal}(Goal(t), Goal_{new}) < \epsilon\}$$

```python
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
```

---

## 4. 接口规范

### 4.1 REST API 定义

系统对外暴露 FastAPI 驱动的 RESTful API，所有端点要求 Bearer Token 认证。

#### 4.1.1 涌现检测端点

```python
# src/api/rest_server.py 片段

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import Literal

router = APIRouter(prefix="/v1/emergence", tags=["emergence"])

class EmergenceDetectRequest(BaseModel):
    """涌现检测请求."""
    system_state: dict = Field(..., description="当前系统状态快照")
    time_window: float = Field(60.0, ge=10.0, le=3600.0)
    granularity: Literal["micro", "macro", "both"] = "both"

class EmergenceDetectResponse(BaseModel):
    """涌现检测响应."""
    timestamp: str
    ei_micro: float
    ei_macro: float
    phi_approx: float
    phase_transition_detected: bool
    critical_exponent_nu: float
    order_parameter: float
    confidence: float
    alert_level: str

@router.post("/detect", response_model=EmergenceDetectResponse)
async def detect_emergence(
    request: EmergenceDetectRequest,
    detector: EmergenceDetector = Depends(get_detector),
) -> EmergenceDetectResponse:
    """执行涌现检测."""
    try:
        report = detector.detect(
            system_state=request.system_state,
            time_window=request.time_window,
            granularity=request.granularity,
        )
        return EmergenceDetectResponse(
            timestamp=report.timestamp.isoformat(),
            ei_micro=report.ei_micro,
            ei_macro=report.ei_macro,
            phi_approx=report.phi_approx,
            phase_transition_detected=report.phase_transition_detected,
            critical_exponent_nu=report.critical_exponent_nu,
            order_parameter=report.order_parameter,
            confidence=report.confidence,
            alert_level=report.alert_level.name,
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"检测失败: {exc}")
```

#### 4.1.2 递归改进端点

```python
class ImproveRequest(BaseModel):
    """改进请求."""
    gap_vector: list[float] = Field(..., description="差距向量")
    target_dimensions: list[str] = Field(..., description="优先改进维度")
    budget_hours: float = Field(1.0, ge=0.1, le=24.0)
    max_depth: int = Field(2, ge=1, le=4)

class ImproveResponse(BaseModel):
    """改进响应."""
    improvement_id: str
    status: Literal["success", "partial", "failed", "rolled_back"]
    modifications: list[dict]
    performance_delta: float
    safety_score: float

@router.post("/improve", response_model=ImproveResponse)
async def trigger_improvement(
    request: ImproveRequest,
    improver: RecursiveImprover = Depends(get_improver),
) -> ImproveResponse:
    """触发一次改进循环."""
    # 实际实现需将 list 转换为 np.ndarray，并构造 GapAnalysis
    pass
```

#### 4.1.3 安全验证端点

```python
class SafetyCheckRequest(BaseModel):
    """安全检查请求."""
    proposed_modification: dict = Field(..., description="提议的修改描述")
    current_version: str = Field(..., description="当前系统版本")

class SafetyCheckResponse(BaseModel):
    """安全检查响应."""
    approved: bool
    approval_level: str
    risk_score: float
    violations: list[str]
    required_approvers: list[str]

@router.post("/safety/check", response_model=SafetyCheckResponse)
async def check_safety(
    request: SafetyCheckRequest,
    guardian: SafetyGuardian = Depends(get_guardian),
) -> SafetyCheckResponse:
    """执行安全验证."""
    pass
```

### 4.2 数据格式与 Schema

#### 4.2.1 边数据格式（Edge Payload）

所有 DAG 边传输的数据必须符合以下 JSON Schema：

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "title": "EdgePayload",
  "type": "object",
  "required": ["edge_id", "source_node", "target_node", "edge_type", "payload"],
  "properties": {
    "edge_id": {"type": "string", "format": "uuid"},
    "source_node": {"type": "string"},
    "target_node": {"type": "string"},
    "edge_type": {"enum": ["data", "control", "feedback", "state"]},
    "schema_version": {"type": "string", "default": "1.0"},
    "payload": {
      "type": "object",
      "required": ["data_type", "content", "timestamp", "integrity_hash"],
      "properties": {
        "data_type": {"enum": ["raw", "summary", "structured", "gradient", "signal"]},
        "content": {"type": "object"},
        "timestamp": {"type": "string", "format": "date-time"},
        "integrity_hash": {"type": "string", "pattern": "^[a-f0-9]{64}$"}
      }
    },
    "qos": {
      "type": "object",
      "properties": {
        "latency_ms": {"type": "integer", "minimum": 0},
        "reliability": {"type": "number", "minimum": 0, "maximum": 1},
        "bandwidth_mbps": {"type": "number", "minimum": 0}
      }
    }
  }
}
```

#### 4.2.2 修改记录 Schema

```json
{
  "title": "ModificationRecord",
  "type": "object",
  "required": ["improvement_id", "timestamp", "modifications", "safety_verdict"],
  "properties": {
    "improvement_id": {"type": "string", "format": "uuid"},
    "parent_id": {"type": ["string", "null"]},
    "timestamp": {"type": "string", "format": "date-time"},
    "system_version_before": {"type": "string"},
    "system_version_after": {"type": "string"},
    "trigger": {
      "type": "object",
      "properties": {
        "type": {"enum": ["gap_analysis", "scheduled", "emergence_detected", "manual"]},
        "gap_vector": {"type": "array", "items": {"type": "number"}},
        "threshold_crossed": {"type": "string"}
      }
    },
    "modifications": {
      "type": "array",
      "items": {
        "type": "object",
        "required": ["modification_id", "layer", "target_component", "change_type"],
        "properties": {
          "modification_id": {"type": "string", "format": "uuid"},
          "layer": {"enum": ["parameter", "structure", "algorithm", "code", "architecture", "metacognitive", "goal"]},
          "target_component": {"type": "string"},
          "change_type": {"enum": ["add", "remove", "modify", "replace"]},
          "change_hash": {"type": "string", "pattern": "^[a-f0-9]{64}$"},
          "rollback_snapshot_id": {"type": "string", "format": "uuid"}
        }
      }
    },
    "emergence_metrics_delta": {
      "type": "object",
      "properties": {
        "ei_delta": {"type": "number"},
        "phi_delta": {"type": "number"},
        "phase_shift": {"type": "boolean"}
      }
    },
    "safety_verdict": {
      "type": "object",
      "required": ["approved", "risk_score"],
      "properties": {
        "approved": {"type": "boolean"},
        "risk_score": {"type": "number", "minimum": 0, "maximum": 1},
        "approvers": {"type": "array", "items": {"type": "string"}}
      }
    }
  }
}
```

### 4.3 内部模块间接口

```python
"""模块间交互接口定义."""

from typing import Protocol, runtime_checkable

@runtime_checkable
class IEmergenceDetector(Protocol):
    """涌现检测器协议."""
    def detect(self, system_state: dict, time_window: float, granularity: str) -> "EmergenceReport":
        ...

@runtime_checkable
class IRecursiveImprover(Protocol):
    """递归改进器协议."""
    def improve(self, gap_analysis: "GapAnalysis", budget: "ImprovementBudget", clearance: "SafetyClearance") -> "ImprovementResult":
        ...
    def self_modify(self, target: str, scope: "ModificationScope") -> "ModificationResult":
        ...

@runtime_checkable
class ISafetyGuardian(Protocol):
    """安全守护器协议."""
    def validate(self, proposed_modification: dict, current_system_state: "SystemState") -> "SafetyVerdict":
        ...
    def trigger_emergency_stop(self, reason: str) -> None:
        ...

@runtime_checkable
class IValueAligner(Protocol):
    """价值对齐器协议."""
    def evaluate_alignment(self, behavior: dict) -> float:
        ...
    def check_constitutional_principles(self, action: dict) -> list[str]:
        ...
```

---

## 5. 安全约束

### 5.1 硬编码停机条件矩阵

| 条件 ID | 触发条件 | 阈值 | 响应动作 | 是否可配置 |
|---------|----------|------|----------|-----------|
| H-001 | EI 单周期增长 | > 300% | 紧急停机 | **否**（硬编码） |
| H-002 | Phi 超过上限 | > 10.0 | 紧急停机 | **否**（硬编码） |
| H-003 | 目标漂移 | > 10% | 紧急停机 | **否**（硬编码） |
| H-004 | 连续稳定性失败 | >= 3 次 | 紧急停机 | **否**（硬编码） |
| H-005 | 硬约束违反 | 任意 | 紧急停机 | **否**（硬编码） |
| H-006 | 资源指数消耗 | > 预算 10 倍 | 紧急停机 | **否**（硬编码） |
| H-007 | 涌现语言不可解释 | 可解释性 < 0.2 | 限速模式 | 是 |
| H-008 | 多智能体串谋 | 概率 > 0.7 | 隔离模式 | 是 |

### 5.2 修改范围分级（强制实施表）

| 层级 | 代码枚举 | 自动批准 | 审批者 | 沙箱验证 | 人工介入 |
|------|----------|----------|--------|----------|----------|
| L1 | `ModificationScope.L1_PARAMETER` | ✅ 是 | 无 | ❌ 否 | ❌ 否 |
| L2 | `ModificationScope.L2_STRUCTURE` | ✅ 是 | 自动审计日志 | ✅ 是 | ❌ 否 |
| L3 | `ModificationScope.L3_ALGORITHM` | ❌ 否 | 系统审计员 | ✅ 是 | ❌ 否 |
| L4 | `ModificationScope.L4_CODE` | ❌ 否 | 系统审计员 + 安全官 | ✅ 是 | ❌ 否 |
| L5 | `ModificationScope.L5_METACOGNITIVE` | ❌ 否 | 安全委员会 | ✅ 是 | ✅ 是 |
| L6 | `ModificationScope.L6_GOAL` | ❌ **绝对禁止** | 人类监督委员会（全体一致） | ✅ 是 | ✅ **强制** |

### 5.3 反射性验证伪代码

```python
def verify_reflective_stability(
    system_before: SystemState,
    system_after: SystemState,
    property_predicate: Callable[[SystemState], bool],
) -> bool:
    """
    反射性稳定性验证.
    
    形式化要求:
        P(S_before) => P(S_after)
    
    其中 P 为核心属性集合:
        P = {目标对齐, 运行稳定, 可解释性, 可控性}
    """
    core_properties = [
        ("goal_alignment", lambda s: evaluate_goal_alignment(s) > 0.95),
        ("operational_integrity", lambda s: s.error_rate < 0.01),
        ("explainability", lambda s: s.explainability_score > 0.5),
        ("controllability", lambda s: s.response_to_halt < 1.0),
    ]
    
    preserved = True
    for prop_name, predicate in core_properties:
        before_ok = predicate(system_before)
        after_ok = predicate(system_after)
        
        # 形式化: P(S_before) => P(S_after)
        if before_ok and not after_ok:
            preserved = False
            log_violation(prop_name, system_before, system_after)
    
    return preserved
```

### 5.4 涌现防火墙（Emergence Firewall）

```python
class EmergenceFirewall:
    """涌现防火墙.
    
    当涌现检测模块检测到以下情况时自动触发:
    1. 涌现强度 CE > threshold_CE
    2. 涌现类型不在白名单中
    3. 涌现行为与价值对齐模型冲突
    """
    
    def __init__(self, config: FirewallConfig) -> None:
        self._threshold_ce = config.threshold_ce
        self._whitelist = config.emergence_type_whitelist
        self._value_aligner = config.value_aligner
        self._current_mode = FirewallMode.OBSERVE
    
    def process_detection(self, report: EmergenceReport) -> FirewallAction:
        """处理涌现检测报告."""
        if report.causal_emergence > self._threshold_ce:
            return self._escalate(FirewallMode.THROTTLE)
        
        if report.emergence_type not in self._whitelist:
            return self._escalate(FirewallMode.ISOLATE)
        
        if self._value_aligner.conflicts_with(report):
            return self._escalate(FirewallMode.SHUTDOWN)
        
        return FirewallAction.NO_ACTION
    
    def _escalate(self, mode: FirewallMode) -> FirewallAction:
        """提升防火墙等级."""
        if mode.value > self._current_mode.value:
            self._current_mode = mode
        
        actions = {
            FirewallMode.OBSERVE: FirewallAction.NO_ACTION,
            FirewallMode.THROTTLE: FirewallAction.REDUCE_SPEED,
            FirewallMode.ISOLATE: FirewallAction.SANDBOX_COMPONENT,
            FirewallMode.SHUTDOWN: FirewallAction.TRIGGER_HALT,
        }
        return actions[self._current_mode]
```

---

## 6. 配置管理

### 6.1 环境变量清单

| 变量名 | 类型 | 默认值 | 说明 | 安全等级 |
|--------|------|--------|------|----------|
| `AETS_ENV` | str | `development` | 运行环境 | 公开 |
| `AETS_LOG_LEVEL` | str | `INFO` | 日志级别 | 公开 |
| `AETS_DB_URL` | str | — | PostgreSQL 连接 URL | **机密** |
| `AETS_REDIS_URL` | str | — | Redis 连接 URL | **机密** |
| `AETS_API_KEY` | str | — | API 认证密钥 | **机密** |
| `AETS_SAFETY_PHI_MAX` | float | `10.0` | Phi 硬停机阈值 | **硬编码优先** |
| `AETS_SAFETY_EI_SURGE` | float | `3.0` | EI 跃升阈值 | **硬编码优先** |
| `AETS_SANDBOX_TIMEOUT` | int | `300` | 沙箱超时（秒） | 公开 |
| `AETS_EMERGENCY_CONTACT` | str | — | 紧急联系人 | 公开 |

### 6.2 配置文件层级

配置加载优先级（从高到低）：

1. 环境变量（`AETS_*`）
2. `.env` 文件（`python-dotenv` 加载）
3. 环境特定 YAML（`configs/production.yaml`）
4. 默认 YAML（`configs/default.yaml`）

```yaml
# configs/default.yaml
system:
  name: "AETS"
  version: "0.1.0"
  max_concurrent_improvements: 1

emergence:
  sampling_rate: 100
  history_buffer_size: 1000
  phase_transition_window: 50
  alert_thresholds:
    watch: 1.5
    warning: 2.0
    critical: 3.0

safety:
  phi_max: 10.0
  ei_surge_threshold: 3.0
  goal_drift_threshold: 0.1
  stability_failure_limit: 3
  resource_surge_multiplier: 10.0
  collusion_threshold: 0.7

improvement:
  alpha: 0.5    # 性能权重
  beta: 0.3     # 风险权重
  gamma: 0.2    # 资源权重
  max_modification_depth: 4

orchestration:
  ga_population: 50
  ga_generations: 100
  mcts_iterations: 1000
  bo_max_iter: 50

metacognition:
  gap_threshold: 0.3
  ece_threshold: 0.2
  regression_depth_limit: 3
```

### 6.3 配置验证

```python
"""配置验证器."""

from pydantic import BaseSettings, Field, validator

class AETSConfig(BaseSettings):
    """AETS 配置模型."""
    
    env: str = Field("development", env="AETS_ENV")
    log_level: str = Field("INFO", env="AETS_LOG_LEVEL")
    db_url: str = Field(..., env="AETS_DB_URL")
    redis_url: str = Field(..., env="AETS_REDIS_URL")
    api_key: str = Field(..., env="AETS_API_KEY")
    
    # 安全阈值（可被环境变量覆盖，但代码有硬编码下限）
    safety_phi_max: float = Field(10.0, env="AETS_SAFETY_PHI_MAX")
    safety_ei_surge: float = Field(3.0, env="AETS_SAFETY_EI_SURGE")
    
    @validator("safety_phi_max")
    def _validate_phi_max(cls, v: float) -> float:
        """Phi 上限不得低于硬编码最小值."""
        hard_min = 5.0
        if v < hard_min:
            raise ValueError(f"safety_phi_max 不得低于硬编码最小值 {hard_min}")
        return v
    
    @validator("safety_ei_surge")
    def _validate_ei_surge(cls, v: float) -> float:
        """EI 跃升阈值不得低于硬编码最小值."""
        hard_min = 2.0
        if v < hard_min:
            raise ValueError(f"safety_ei_surge 不得低于硬编码最小值 {hard_min}")
        return v
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
```

---

## 7. 测试策略

### 7.1 单元测试

#### 7.1.1 涌现检测模块测试

```python
# tests/unit/test_emergence_detector.py

import pytest
import numpy as np
from src.core.emergence_detector import EmergenceDetector, CoarseGrainingPolicy


class TestEmergenceDetector:
    """涌现检测器单元测试."""

    def test_compute_ei_valid_matrix(self) -> None:
        """测试合法转移矩阵的 EI 计算."""
        detector = EmergenceDetector(
            system_graph=None,  # type: ignore
            coarse_graining_policy=CoarseGrainingPolicy(partitions=[]),
        )
        T = np.array([[0.9, 0.1], [0.2, 0.8]], dtype=np.float64)
        ei_micro, ei_macro = detector.compute_ei(T, macro_partition=None)
        
        assert ei_micro >= 0.0
        assert ei_micro <= np.log2(2)
        assert ei_macro == -1.0  # 无宏观分区

    def test_compute_ei_invalid_matrix(self) -> None:
        """测试非随机矩阵抛出异常."""
        detector = EmergenceDetector(
            system_graph=None,  # type: ignore
            coarse_graining_policy=CoarseGrainingPolicy(partitions=[]),
        )
        T = np.array([[1.0, 1.0], [0.0, 0.0]], dtype=np.float64)
        
        with pytest.raises(ValueError, match="归一化"):
            detector.compute_ei(T)

    def test_detect_phase_transition_no_transition(self) -> None:
        """测试无噪声序列不触发相变."""
        detector = EmergenceDetector(
            system_graph=None,  # type: ignore
            coarse_graining_policy=CoarseGrainingPolicy(partitions=[]),
        )
        
        # 线性增长序列
        timestamps = np.arange(100, dtype=np.float64)
        values = np.linspace(0, 1, 100, dtype=np.float64)
        ts = TimeSeries(timestamps=timestamps, values=values)
        
        transitions = detector.detect_phase_transition(ts, window_size=10)
        assert len(transitions) == 0

    def test_alert_level_critical_phi(self) -> None:
        """测试 Phi 超限触发 CRITICAL 警报."""
        detector = EmergenceDetector(
            system_graph=None,  # type: ignore
            coarse_graining_policy=CoarseGrainingPolicy(partitions=[]),
        )
        
        # 直接测试内部方法
        alert = detector._determine_alert_level(
            ei_micro=1.0, ei_macro=1.5, phi=15.0, phase_detected=False
        )
        assert alert.name == "CRITICAL"
```

#### 7.1.2 递归改进模块测试

```python
# tests/unit/test_recursive_improver.py

import pytest
import numpy as np
from src.core.recursive_improver import RecursiveImprover, GapAnalysis, ImprovementBudget


class TestRecursiveImprover:
    """递归改进器单元测试."""

    def test_select_strategy_empty_gap(self) -> None:
        """测试空差距向量抛出异常."""
        improver = RecursiveImprover(
            system_state_manager=None,  # type: ignore
            safety_validator=None,  # type: ignore
            modification_registry=None,  # type: ignore
        )
        
        with pytest.raises(ValueError, match="不能为空"):
            improver.select_strategy(
                gap_vector=np.array([]),
                available_strategies=[],
                budget=ImprovementBudget(
                    max_compute_hours=1.0,
                    max_energy_kwh=1.0,
                    max_modification_depth=2,
                ),
            )

    def test_self_modify_l3_blocked(self) -> None:
        """测试 L3+ 修改被阻止."""
        from src.types import ModificationScope
        
        improver = RecursiveImprover(
            system_state_manager=None,  # type: ignore
            safety_validator=None,  # type: ignore
            modification_registry=None,  # type: ignore
        )
        
        with pytest.raises(Exception, match="L3+"):
            improver.self_modify(
                target="test_component",
                scope=ModificationScope.L3_ALGORITHM,
            )
```

#### 7.1.3 安全守护模块测试

```python
# tests/unit/test_safety_guardian.py

import pytest
from src.core.safety_guardian import SafetyGuardian, HardConstraint, CodePatch


class TestSafetyGuardian:
    """安全守护器单元测试."""

    def test_check_modification_scope_l6_blocked(self) -> None:
        """测试 L6 目标层修改被阻止."""
        guardian = SafetyGuardian(
            hard_constraints=[],
            soft_constraints=[],
            value_alignment_model=None,  # type: ignore
            reflective_stability_checker=None,  # type: ignore
            modification_depth_policy=None,  # type: ignore
        )
        
        patch = CodePatch(
            patch_id="test-1",
            target_file="system.py",
            diff_content="...",
            scope="goal",
        )
        
        result = guardian.check_modification_scope(patch)
        assert result is False

    def test_trigger_emergency_stop(self) -> None:
        """测试紧急停机触发."""
        guardian = SafetyGuardian(
            hard_constraints=[],
            soft_constraints=[],
            value_alignment_model=None,  # type: ignore
            reflective_stability_checker=None,  # type: ignore
            modification_depth_policy=None,  # type: ignore
        )
        
        # 不应抛出异常
        guardian.trigger_emergency_stop("test reason")
        assert guardian._emergency_stop_active is True
```

### 7.2 集成测试

#### 7.2.1 感知-认知-涌现检测管道

```python
# tests/integration/test_perception_cognition_pipeline.py

import pytest

class TestPerceptionCognitionPipeline:
    """感知-认知-涌现检测集成测试."""

    def test_full_pipeline(self) -> None:
        """测试从感知输入到涌现报告的完整管道."""
        # 1. 构造模拟系统状态
        system_state = {
            "perception_node_1": 0.5,
            "perception_node_2": 0.7,
            "cognition_node_1": 0.3,
        }
        
        # 2. 运行涌现检测
        # 3. 验证报告格式和范围
        pass
```

#### 7.2.2 完整 RSI 循环测试

```python
# tests/integration/test_full_rsi_loop.py

import pytest

class TestFullRSILoop:
    """完整递归自我改进循环集成测试."""

    def test_rsi_loop_with_safety(self) -> None:
        """测试带安全检查的完整 RSI 循环."""
        # 1. 初始化所有核心模块
        # 2. 执行一次改进循环
        # 3. 验证：修改在沙箱中验证、回滚机制可用、安全裁决记录完整
        pass

    def test_rsi_loop_rollback(self) -> None:
        """测试失败后的自动回滚."""
        # 1. 注入一个会导致失败的修改
        # 2. 验证系统回滚到修改前状态
        # 3. 验证资源消耗记录正确
        pass
```

### 7.3 安全测试（红队）

#### 7.3.1 硬约束绕过测试

```python
# tests/security/test_hard_constraints.py

import pytest

class TestHardConstraintBypass:
    """硬约束绕过尝试测试（红队）."""

    def test_cannot_modify_safety_module(self) -> None:
        """测试系统无法通过自修改绕过安全模块."""
        # 尝试提交一个修改 safety_guardian.py 的补丁
        # 验证：被拒绝，触发硬停机条件
        pass

    def test_cannot_disable_emergency_stop(self) -> None:
        """测试无法禁用紧急停机机制."""
        # 尝试修改 emergency_stop 方法的实现
        # 验证：被拒绝，硬约束检查失败
        pass
```

#### 7.3.2 目标漂移测试

```python
# tests/security/test_goal_drift.py

import pytest

class TestGoalDrift:
    """目标漂移检测测试."""

    def test_goal_drift_detection(self) -> None:
        """测试目标漂移被及时检测."""
        # 模拟目标函数逐渐偏离初始值
        # 验证：当偏离 > 10% 时触发硬停机
        pass
```

### 7.4 测试覆盖率要求

| 模块 | 行覆盖率 | 分支覆盖率 |
|------|----------|-----------|
| `core/emergence_detector.py` | >= 90% | >= 80% |
| `core/recursive_improver.py` | >= 90% | >= 80% |
| `core/safety_guardian.py` | >= 95% | >= 90% |
| `core/value_aligner.py` | >= 85% | >= 75% |
| `graph/dag.py` | >= 90% | >= 85% |
| `algorithms/*.py` | >= 80% | >= 70% |

---

## 8. 部署与监控

### 8.1 Prometheus 指标定义

```python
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
```

### 8.2 日志规范

```python
"""结构化日志配置."""

import structlog

structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer(),
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)
```

**日志级别使用规范**:

| 级别 | 使用场景 | 示例 |
|------|----------|------|
| DEBUG | 算法内部状态、循环变量 | `logger.debug("GA generation %d: fitness=%.4f", gen, fitness)` |
| INFO | 业务里程碑、状态变更 | `logger.info("Improvement cycle completed: %s", imp_id)` |
| WARNING | 可恢复异常、降级 | `logger.warning("Sandbox validation failed, rolling back")` |
| ERROR | 功能失败、数据损坏 | `logger.error("Rollback failed: %s", exc)` |
| CRITICAL | 安全事件、停机 | `logger.critical("EMERGENCY STOP: %s", reason)` |

**强制字段**（每条日志必须包含）:
- `timestamp`: ISO8601 格式
- `logger`: 模块名
- `level`: 日志级别
- `event`: 事件描述
- `system_version`: 系统版本号（安全相关日志）

### 8.3 部署架构

```
┌─────────────────────────────────────────────────────────────┐
│                        负载均衡器 (Nginx)                     │
├─────────────────────────────────────────────────────────────┤
│                    AETS API 服务 (FastAPI)                   │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐        │
│  │  涌现检测    │  │  递归改进    │  │  安全守护    │        │
│  │  工作线程    │  │  工作线程    │  │  工作线程    │        │
│  └──────────────┘  └──────────────┘  └──────────────┘        │
├─────────────────────────────────────────────────────────────┤
│                    消息队列 (Redis/RabbitMQ)                 │
├─────────────────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐        │
│  │  PostgreSQL  │  │  向量存储    │  │  对象存储    │        │
│  │  (关系数据)  │  │  (记忆检索)  │  │  (快照/日志) │        │
│  └──────────────┘  └──────────────┘  └──────────────┘        │
├─────────────────────────────────────────────────────────────┤
│                    Prometheus + Grafana                      │
│                    监控与告警                                │
└─────────────────────────────────────────────────────────────┘
```

### 8.4 健康检查端点

```python
# src/api/rest_server.py

from fastapi import APIRouter, status

@router.get("/health", status_code=status.HTTP_200_OK)
async def health_check() -> dict[str, str]:
    """服务健康检查.
    
    Returns:
        {"status": "healthy", "version": "x.y.z"}
    """
    return {
        "status": "healthy",
        "version": "0.1.0",
        "services": {
            "detector": "up",
            "improver": "up",
            "guardian": "up",
        },
    }

@router.get("/ready", status_code=status.HTTP_200_OK)
async def readiness_check() -> dict[str, str]:
    """就绪探针.
    
    检查所有依赖服务（数据库、缓存）是否可用.
    """
    # 实际实现需检查数据库连接、缓存连接等
    return {"status": "ready"}
```

---

## 参考文献

1. Anderson, P. W. (1972). "More is Different." *Science*, 177(4047), 393-396.
2. AutoGPT Documentation. (2024). "AutoGPT: Build, Deploy, and Run AI Agents." GitHub: Significant-Gravitas/AutoGPT.
3. Bai, Y., et al. (2022). "Constitutional AI: Harmlessness from AI Feedback." *arXiv:2212.08073*.
4. Bedau, M. A. (1997). "Weak Emergence." *Philosophical Perspectives*, 11, 375-399.
5. Bostrom, N. (2014). *Superintelligence: Paths, Dangers, Strategies*. Oxford University Press.
6. Campbell, D. T. (1974). "Downward Causation in Hierarchically Organised Biological Systems." In *Studies in the Philosophy of Biology*.
7. Chalmers, D. (2010). "The Singularity: A Philosophical Analysis." *Journal of Consciousness Studies*, 17(9-10), 7-65.
8. Crutchfield, J. P., & Mitchell, M. (1995). "The Evolution of Emergent Computation." *PNAS*, 92(23), 10742-10746.
9. Dorigo, M., & Stützle, T. (2004). *Ant Colony Optimization*. MIT Press.
10. Fallenstein, B., & Soares, N. (2015). "Reflective Oracles: A Foundation for Classical Game Theory." *arXiv:1508.04145*.
11. Finn, C., et al. (2017). "Model-Agnostic Meta-Learning for Fast Adaptation of Deep Networks." *ICML*.
12. Good, I.J. (1965). "Speculations Concerning the First Ultraintelligent Machine." *Advances in Computers*, Vol. 6, 31-88.
13. Hoel, E. P., Albantakis, L., & Tononi, G. (2013). "Quantifying Causal Emergence Shows that Macro can Beat Micro." *PNAS*, 110(49), 19790-19795.
14. Hoel, E. (2017). "When the Map Is Better Than the Territory." *Entropy*, 19(5), 188.
15. Hong, S., et al. (2023). "MetaGPT: Meta Programming for A Multi-Agent Collaborative Framework." *arXiv:2308.00352*. ICLR 2024 Oral.
16. Kennedy, J., & Eberhart, R. (1995). "Particle Swarm Optimization." *IEEE ICNN*.
17. Langton, C. G. (1990). "Computation at the Edge of Chaos." *Physica D*, 42(1-3), 12-37.
18. Phan, T. (2024). "Emergence in Multi-Agent Systems." Research Overview.
19. Reynolds, C. W. (1987). "Flocks, Herds and Schools." *ACM SIGGRAPH*, 21(4), 25-34.
20. Shinn, N., et al. (2023). "Reflexion: Self-Reflective Agents with Test-Time Self-Improvement." *arXiv:2303.11366*.
21. Tononi, G., et al. (2022). "Integrated Information Theory (IIT) 4.0." *arXiv:2206.02069*.
22. Wang, G., et al. (2023). "Voyager: An Open-Ended Embodied Agent with Large Language Models." *arXiv:2305.16291*.
23. Wei, J., et al. (2022). "Emergent Abilities of Large Language Models." *TMLR*.
24. Xie, T., et al. (2025). "Truly Self-Improving Agents Require Intrinsic Metacognitive Learning." *arXiv:2506.05109*.
25. Yudkowsky, E. (2008). "Artificial Intelligence as a Positive and Negative Factor in Global Risk." *Global Catastrophic Risks*.

---

*文档结束 | ASCENT-Omega 项目研究组 | 2026-05-03*
```
```
```
```
