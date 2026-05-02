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
