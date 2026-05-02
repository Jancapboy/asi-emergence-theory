#!/usr/bin/env python3
"""Extract Python code blocks from DEV_SPEC.md."""

import re
import os

with open('DEV_SPEC.md', 'r') as f:
    content = f.read()

blocks = re.findall(r'```python\n(.*?)\n```', content, re.DOTALL)

# Manual mapping based on content inspection
file_map = {
    0: 'src/__init__.py',
    1: 'src/types.py',
    2: 'src/core/emergence_detector.py',
    3: 'src/core/recursive_improver.py',
    4: 'src/core/metacognitive_monitor.py',
    5: 'src/core/orchestration_optimizer.py',
    6: 'src/core/safety_guardian.py',
    7: 'src/graph/agent_network.py',  # Contains Node, Edge, DAG, AgentNetwork
    8: 'src/core/value_aligner.py',
    9: 'src/api/rest_server.py',
    10: 'src/api/schemas.py',  # ImproveRequest etc
    11: 'src/api/schemas_safety.py',  # SafetyCheckRequest
    12: 'src/api/interfaces.py',
    13: 'src/safety/reflective_stability.py',
    14: 'src/safety/emergence_firewall.py',
    15: 'src/config.py',
    16: 'tests/unit/test_emergence_detector.py',
    17: 'tests/unit/test_recursive_improver.py',
    18: 'tests/unit/test_safety_guardian.py',
    19: 'tests/integration/test_perception_cognition_pipeline.py',
    20: 'tests/integration/test_full_rsi_loop.py',
    21: 'tests/security/test_hard_constraints.py',
    22: 'tests/security/test_goal_drift.py',
    23: 'src/utils/prometheus_metrics.py',
    24: 'src/utils/logging_config.py',
    25: 'src/api/rest_server.py',  # duplicate, skip
}

for idx, path in file_map.items():
    if idx >= len(blocks):
        continue
    block = blocks[idx]
    # For block 25 (duplicate rest_server), skip
    if idx == 25:
        continue
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w') as f:
        f.write(block + '\n')
    print(f"Written: {path} ({len(block)} chars)")

# Special handling: block 7 contains Node, Edge, DAG, AgentNetwork
# We need to split into separate files for dag.py, node.py, edge.py, agent_network.py
print("\nDone extracting from DEV_SPEC.")
