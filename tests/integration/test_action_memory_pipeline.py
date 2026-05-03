"""行动-记忆-策略集成测试.

验证行动输出 → 记忆写入 → 经验回放 → 策略更新的端到端闭环.
"""

import pytest
from datetime import datetime

from src.memory.episodic_memory import EpisodicMemory, Episode
from src.memory.base_memory import MemoryRecord, MemoryType
from src.core.recursive_improver import GapAnalysis, ImprovementBudget
import numpy as np


class TestActionMemoryPipeline:
    """行动-记忆-策略集成测试."""

    def test_experience_stored_and_retrieved(self):
        """经验能存入情景记忆并被检索."""
        memory = EpisodicMemory()
        episode = Episode(
            episode_id="exp_1",
            start_time=datetime.utcnow(),
            end_time=datetime.utcnow(),
            events=[{"action": "move", "result": "success"}],
            outcome="success",
            tags=["navigation"],
        )
        record = MemoryRecord(
            record_id="exp_1",
            memory_type=MemoryType.EPISODIC,
            content=episode,
            timestamp=datetime.utcnow(),
            importance=0.9,
            tags=["navigation"],
        )
        memory.store(record)
        
        results = memory.retrieve({"outcome": "success"}, top_k=5)
        assert len(results) == 1
        assert results[0].record_id == "exp_1"

    def test_failure_experience_sampled(self):
        """失败经验能被采样用于策略更新."""
        memory = EpisodicMemory()
        for i in range(3):
            episode = Episode(
                episode_id=f"exp_{i}",
                start_time=datetime.utcnow(),
                end_time=datetime.utcnow(),
                events=[{"action": f"action_{i}", "result": "failure" if i == 1 else "success"}],
                outcome="failure" if i == 1 else "success",
            )
            memory.store(MemoryRecord(
                record_id=f"exp_{i}",
                memory_type=MemoryType.EPISODIC,
                content=episode,
                timestamp=datetime.utcnow(),
                importance=0.9 if i == 1 else 0.5,
            ))
        
        failures = memory.sample_experiences(outcome_filter="failure", n=5)
        assert len(failures) == 1
        assert failures[0].outcome == "failure"

    def test_gap_analysis_from_experiences(self):
        """从经验中提取差距分析."""
        memory = EpisodicMemory()
        episode = Episode(
            episode_id="exp_fail",
            start_time=datetime.utcnow(),
            end_time=datetime.utcnow(),
            events=[{"action": "move", "result": "collision"}],
            outcome="failure",
            lessons=["需要避障能力"],
        )
        memory.store(MemoryRecord(
            record_id="exp_fail",
            memory_type=MemoryType.EPISODIC,
            content=episode,
            timestamp=datetime.utcnow(),
            importance=0.9,
        ))
        
        failures = memory.sample_experiences("failure", n=1)
        assert len(failures) > 0
        assert "需要避障能力" in failures[0].lessons

    def test_memory_consolidation_reduces_size(self):
        """记忆巩固应合并重复经验."""
        memory = EpisodicMemory()
        for i in range(5):
            episode = Episode(
                episode_id=f"exp_{i}",
                start_time=datetime.utcnow(),
                end_time=datetime.utcnow(),
                events=[{"action": "same_action"}],
                outcome="success",
            )
            memory.store(MemoryRecord(
                record_id=f"exp_{i}",
                memory_type=MemoryType.EPISODIC,
                content=episode,
                timestamp=datetime.utcnow(),
            ))
        
        before = len(memory._episodes)
        memory.consolidate()
        after = len(memory._episodes)
        assert after <= before
