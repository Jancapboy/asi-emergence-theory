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

@dataclass(frozen=True, slots=True)
class SafetyConstraint:
    """安全约束."""
    constraint_id: str
    name: str
    predicate: str
    penalty_weight: float = 1.0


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
