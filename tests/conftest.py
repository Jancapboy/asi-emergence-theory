"""pytest fixtures."""

import pytest
from src.graph.dag import DAG
from src.core.emergence_detector import CoarseGrainingPolicy


@pytest.fixture
def empty_dag():
    return DAG()


@pytest.fixture
def sample_system_state():
    return {
        "perception_node_1": 0.5,
        "perception_node_2": 0.7,
        "cognition_node_1": 0.3,
    }


@pytest.fixture
def coarse_policy():
    return CoarseGrainingPolicy(partitions=[[0, 1], [2]])
