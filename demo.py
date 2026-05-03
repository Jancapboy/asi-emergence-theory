import sys
import numpy as np
from src.graph.dag import DAG
from src.core.emergence_detector import EmergenceDetector, CoarseGrainingPolicy

# 构建一个简单的DAG系统
dag = DAG(dag_id="demo_dag")
for i in range(8):
    dag.add_node(f"n{i}", parameters={"type": "cognition"})

# 粗粒化策略: 分4组
policy = CoarseGrainingPolicy(partitions=[[0,1],[2,3],[4,5],[6,7]], method="manual")

# 创建检测器
ed = EmergenceDetector(system_graph=dag, coarse_graining_policy=policy, sampling_rate=10)
print("=== AETS 涌现检测器演示 ===")
print(f"DAG ID: {dag.dag_id}")
print(f"节点数: {len(dag.nodes)}")
print(f"粗粒化分组: {policy.partitions}")
print()

# 积累足够的状态样本到缓冲区（使用确定性序列确保转移矩阵有效）
import numpy as np
np.random.seed(42)

# 先生成600个状态，确保状态值平滑变化以便产生有效转移
for t in range(600):
    phase = t / 600.0 * 2 * np.pi
    s = {}
    for i in range(8):
        # 缓慢变化 + 小噪声
        val = np.sin(phase + i * 0.5) * 0.5 + 0.5 + np.random.randn(4) * 0.02
        s[f"n{i}"] = np.clip(val, 0, 1)
    micro = ed._extract_micro_state(s)
    ed._state_buffer.append(micro)
    if len(ed._state_buffer) > ed._buffer_size:
        ed._state_buffer.pop(0)

# 现在可以正式检测了
state1 = {f"n{i}": np.random.rand(4) for i in range(8)}
report1 = ed.detect(state1, time_window=60.0, granularity="micro")
print("--- 测试1: 随机噪声 ---")
print(f"EI微观: {report1.ei_micro:.4f}")
print(f"EI宏观: {report1.ei_macro:.4f}")
print(f"Phi近似: {report1.phi_approx:.4f}")
print(f"相变: {report1.phase_transition_detected}")
print(f"置信度: {report1.confidence:.4f}")
print(f"警报: {report1.alert_level.name}")
print()

# 测试2: 强相关状态
base = np.random.rand(4)
state2 = {f"n{i}": base + np.random.randn(4)*0.05 for i in range(8)}
report2 = ed.detect(state2, time_window=60.0, granularity="macro")
print("--- 测试2: 高相关状态 ---")
print(f"EI微观: {report2.ei_micro:.4f}")
print(f"EI宏观: {report2.ei_macro:.4f}")
print(f"Phi近似: {report2.phi_approx:.4f}")
print(f"相变: {report2.phase_transition_detected}")
print(f"置信度: {report2.confidence:.4f}")
print(f"警报: {report2.alert_level.name}")
print()
print("=== 演示完成 ===")
