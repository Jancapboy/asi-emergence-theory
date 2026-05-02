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
