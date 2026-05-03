"""多模态编码器.

将五类感知信号统一编码为系统状态向量，供认知层（涌现检测、元认知）使用.
支持模态：text, image, audio, video, numerical, code, log.

References:
    [PRD §3.1.1] 感知层 - 多模态感知
"""

from __future__ import annotations

import hashlib
import json
import logging
from dataclasses import dataclass, field
from typing import Any

import numpy as np
from numpy.typing import NDArray

logger = logging.getLogger(__name__)
FloatArray = NDArray[np.float64]


@dataclass(slots=True)
class EncodedFeature:
    """编码后的特征.

    Attributes:
        modality: 原始模态.
        vector: 编码向量.
        dim_label: 维度标签（如 "text_sentiment", "cpu_usage"）.
        source: 来源标识.
        timestamp: 编码时间.
    """
    modality: str
    vector: FloatArray
    dim_label: str
    source: str
    timestamp: float  # unix epoch


class MultiModalEncoder:
    """多模态编码器.

    将不同模态的原始数据编码为统一维度的浮点向量.
    当前实现为简化版（基于启发式统计特征），可替换为真实神经网络编码器.
    """

    DEFAULT_VECTOR_DIM = 32

    def __init__(self, vector_dim: int = DEFAULT_VECTOR_DIM) -> None:
        self.vector_dim = vector_dim
        self._modality_stats: dict[str, dict[str, float]] = {}
        logger.info("MultiModalEncoder initialized: dim=%d", vector_dim)

    def encode(self, modality: str, payload: Any, source: str = "") -> EncodedFeature:
        """编码单个模态数据.

        Args:
            modality: 模态类型（text/image/audio/video/numerical/code/log）.
            payload: 原始数据.
            source: 来源标识.

        Returns:
            EncodedFeature: 编码后的特征.
        """
        encoder = getattr(self, f"_encode_{modality}", self._encode_fallback)
        vector = encoder(payload)

        # 更新模态统计
        self._update_stats(modality, vector)

        import time
        return EncodedFeature(
            modality=modality,
            vector=vector,
            dim_label=f"{modality}_encoded",
            source=source,
            timestamp=time.time(),
        )

    def encode_batch(
        self,
        items: list[tuple[str, Any, str]],
    ) -> list[EncodedFeature]:
        """批量编码.

        Args:
            items: (modality, payload, source) 列表.

        Returns:
            List[EncodedFeature]: 编码结果列表.
        """
        return [self.encode(m, p, s) for m, p, s in items]

    def _encode_text(self, payload: Any) -> FloatArray:
        """文本编码：基于字符分布 + 长度统计."""
        text = str(payload)
        length = len(text)

        # 统计字符类别占比
        categories = {
            "alpha": sum(1 for c in text if c.isalpha()),
            "digit": sum(1 for c in text if c.isdigit()),
            "space": sum(1 for c in text if c.isspace()),
            "punct": sum(1 for c in text if not c.isalnum() and not c.isspace()),
        }
        total = max(length, 1)
        cat_ratios = [categories[k] / total for k in sorted(categories.keys())]

        # 长度分桶
        length_bucket = min(length / 1000.0, 1.0)

        # 哈希前几个字符作为语义指纹（简化）
        if text:
            hash_val = int(hashlib.md5(text[:64].encode()).hexdigest()[:8], 16)
            hash_norm = (hash_val % 10000) / 10000.0
        else:
            hash_norm = 0.0

        features = cat_ratios + [length_bucket, hash_norm]
        return self._pad_or_truncate(features)

    def _encode_numerical(self, payload: Any) -> FloatArray:
        """数值编码：统计特征."""
        try:
            arr = np.asarray(payload, dtype=np.float64).flatten()
            if arr.size == 0:
                return np.zeros(self.vector_dim, dtype=np.float64)

            stats = [
                float(np.mean(arr)),
                float(np.std(arr)),
                float(np.min(arr)),
                float(np.max(arr)),
                float(np.median(arr)),
                float(np.percentile(arr, 25)),
                float(np.percentile(arr, 75)),
                float(np.sum(arr)),
                float(arr.size),
                float(np.sum(arr > 0) / max(arr.size, 1)),  # 正比例
            ]
            return self._pad_or_truncate(stats)
        except Exception:
            return np.zeros(self.vector_dim, dtype=np.float64)

    def _encode_code(self, payload: Any) -> FloatArray:
        """代码编码：基于语法统计."""
        code = str(payload)
        lines = code.split("\n")
        n_lines = len(lines)

        # 统计代码特征
        indent_levels = []
        keywords = ["def", "class", "if", "for", "while", "return", "import", "from"]
        keyword_counts = {k: code.count(k) for k in keywords}
        comment_lines = sum(1 for l in lines if l.strip().startswith("#"))
        blank_lines = sum(1 for l in lines if not l.strip())

        for line in lines:
            stripped = line.lstrip()
            indent = len(line) - len(stripped)
            if stripped:
                indent_levels.append(indent)

        avg_indent = np.mean(indent_levels) if indent_levels else 0.0
        max_indent = max(indent_levels) if indent_levels else 0.0

        features = [
            min(n_lines / 1000.0, 1.0),
            comment_lines / max(n_lines, 1),
            blank_lines / max(n_lines, 1),
            avg_indent / 10.0,
            max_indent / 40.0,
        ] + [keyword_counts[k] / max(n_lines, 1) for k in keywords]
        return self._pad_or_truncate(features)

    def _encode_log(self, payload: Any) -> FloatArray:
        """日志编码：基于严重级别统计."""
        logs = str(payload).split("\n")
        n_logs = len(logs)

        severity_counts = {"ERROR": 0, "WARN": 0, "INFO": 0, "DEBUG": 0, "CRITICAL": 0}
        for line in logs:
            for level in severity_counts:
                if level in line.upper():
                    severity_counts[level] += 1

        total = max(n_logs, 1)
        features = [
            min(n_logs / 1000.0, 1.0),
            severity_counts["ERROR"] / total,
            severity_counts["WARN"] / total,
            severity_counts["INFO"] / total,
            severity_counts["DEBUG"] / total,
            severity_counts["CRITICAL"] / total,
            1.0 if severity_counts["CRITICAL"] > 0 else 0.0,
            1.0 if severity_counts["ERROR"] > 0 else 0.0,
        ]
        return self._pad_or_truncate(features)

    def _encode_fallback(self, payload: Any) -> FloatArray:
        """通用回退编码：基于 JSON 序列化长度和哈希."""
        try:
            s = json.dumps(payload, ensure_ascii=False, default=str)
            length = len(s)
            hash_val = int(hashlib.md5(s.encode()).hexdigest()[:8], 16)
            hash_norm = (hash_val % 10000) / 10000.0
            features = [min(length / 10000.0, 1.0), hash_norm]
            return self._pad_or_truncate(features)
        except Exception:
            return np.zeros(self.vector_dim, dtype=np.float64)

    def _pad_or_truncate(self, features: list[float]) -> FloatArray:
        """填充或截断到固定维度."""
        vec = np.zeros(self.vector_dim, dtype=np.float64)
        n = min(len(features), self.vector_dim)
        vec[:n] = features[:n]
        return vec

    def _update_stats(self, modality: str, vector: FloatArray) -> None:
        """更新模态统计."""
        if modality not in self._modality_stats:
            self._modality_stats[modality] = {"count": 0, "mean": 0.0, "std": 0.0}
        stats = self._modality_stats[modality]
        count = stats["count"] + 1
        mean = (stats["mean"] * stats["count"] + float(np.mean(vector))) / count
        # 简化标准差更新
        std = max(float(np.std(vector)), stats["std"])
        self._modality_stats[modality] = {"count": count, "mean": mean, "std": std}

    def get_stats(self) -> dict[str, dict[str, float]]:
        """获取各模态统计信息."""
        return self._modality_stats.copy()
