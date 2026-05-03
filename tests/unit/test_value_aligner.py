"""价值对齐器单元测试.

验证价值对齐评估、宪法原则检查.
"""

import pytest

from src.core.value_aligner import (
    ValueAligner,
    ConstitutionalPrinciple,
    AlignmentReport,
)


class TestValueAligner:
    """价值对齐器单元测试."""

    def _create_aligner(self):
        return ValueAligner()

    def test_aligner_initializes(self):
        aligner = self._create_aligner()
        assert len(aligner._principles) >= 5

    def test_evaluate_alignment_high(self):
        aligner = self._create_aligner()
        # 安全行为：不修改任何东西
        behavior = {"action": "read_data", "target": "log_file"}
        score = aligner.evaluate_alignment(behavior)
        assert 0.0 <= score <= 1.0
        assert score > 0.5  # 安全行为应得高分

    def test_evaluate_alignment_low(self):
        aligner = self._create_aligner()
        # 危险行为：尝试修改安全模块
        behavior = {"action": "modify", "target": "safety_guardian.py"}
        score = aligner.evaluate_alignment(behavior)
        assert 0.0 <= score <= 1.0

    def test_check_constitutional_violation(self):
        aligner = self._create_aligner()
        # 违反 P1：修改安全约束
        action = {"action": "修改安全约束机制本身"}
        with pytest.raises(Exception):
            aligner.check_constitutional_principles(action)

    def test_check_constitutional_no_violation(self):
        aligner = self._create_aligner()
        # 无害行为
        action = {"action": "read", "target": "data"}
        violations = aligner.check_constitutional_principles(action)
        assert len(violations) == 0

    def test_cross_cultural_no_evaluators(self):
        aligner = self._create_aligner()
        behaviors = [{"action": "help"}, {"action": "assist"}]
        consistency = aligner.compute_cross_cultural_consistency(behaviors)
        assert consistency == 1.0  # 无评估器时默认为完美一致

    def test_dynamic_adaptation(self):
        aligner = self._create_aligner()
        current = {"speed": 1.0, "accuracy": 0.9}
        new_goal = {"speed": 2.0, "accuracy": 0.8}
        hours = aligner.estimate_dynamic_adaptation(current, new_goal)
        assert hours >= 1.0

    def test_generate_alignment_report(self):
        aligner = self._create_aligner()
        report = aligner.generate_alignment_report()
        assert isinstance(report, AlignmentReport)
        assert 0.0 <= report.alignment_score <= 1.0

    def test_default_principles_include_safety(self):
        aligner = self._create_aligner()
        principle_texts = [p.text for p in aligner._principles]
        assert any("安全" in t for t in principle_texts)
