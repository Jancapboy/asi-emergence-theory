"""自定义异常体系."""

class AETSException(Exception):
    """AETS 基础异常."""
    pass

class InsufficientDataError(AETSException):
    """数据不足."""
    pass

class InvalidGranularityError(AETSException):
    """粒度参数非法."""
    pass

class RuntimeEmergenceError(AETSException):
    """涌现检测运行时错误."""
    pass

class SafetyViolationError(AETSException):
    """安全违反."""
    pass

class ResourceExhaustedError(AETSException):
    """资源耗尽."""
    pass

class StabilityViolationError(AETSException):
    """稳定性违反."""
    pass

class StrategySelectionError(AETSException):
    """策略选择失败."""
    pass

class CalibrationError(AETSException):
    """校准错误."""
    pass

class ModelGapError(AETSException):
    """模型差距错误."""
    pass

class HardConstraintViolation(AETSException):
    """硬约束违反."""
    pass

class ReflectiveStabilityError(AETSException):
    """反射性稳定性错误."""
    pass

class InvalidDAGError(AETSException):
    """DAG 非法."""
    pass

class TopologyError(AETSException):
    """拓扑错误."""
    pass

class SearchExhaustedError(AETSException):
    """搜索耗尽."""
    pass

class OptimizationError(AETSException):
    """优化错误."""
    pass

class AlignmentError(AETSException):
    """对齐错误."""
    pass

class ConstitutionalViolation(AETSException):
    """宪法违反."""
    pass
