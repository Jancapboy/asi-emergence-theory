"""序列化/反序列化工具.

负责系统状态快照、DAG 拓扑、记忆内容的持久化与跨进程传输.

References:
    [DEV_SPEC §1.1] 项目结构 - utils/serialization.py
"""

from __future__ import annotations

import json
import logging
import pickle
from typing import Any

logger = logging.getLogger(__name__)


class Serializer:
    """序列化器.

    支持 JSON（人类可读）和 pickle（二进制高效）两种格式.
    """

    @staticmethod
    def to_json(obj: Any, indent: int | None = None) -> str:
        """序列化为 JSON 字符串.

        对于不可 JSON 序列化的对象，使用 str() 回退.
        """
        try:
            return json.dumps(obj, indent=indent, ensure_ascii=False, default=str)
        except Exception as exc:
            logger.warning("JSON serialization failed: %s", exc)
            return json.dumps({"error": str(exc), "fallback": str(obj)})

    @staticmethod
    def from_json(data: str) -> Any:
        """从 JSON 字符串反序列化."""
        return json.loads(data)

    @staticmethod
    def to_pickle(obj: Any) -> bytes:
        """序列化为 pickle 字节."""
        return pickle.dumps(obj, protocol=pickle.HIGHEST_PROTOCOL)

    @staticmethod
    def from_pickle(data: bytes) -> Any:
        """从 pickle 字节反序列化."""
        return pickle.loads(data)

    @staticmethod
    def to_dict(obj: Any) -> dict[str, Any]:
        """尝试将对象转换为字典（用于 JSON 兼容）.

        支持 dataclass 和常见容器类型.
        """
        if hasattr(obj, "__dataclass_fields__"):
            return {k: Serializer.to_dict(v) for k, v in obj.__dict__.items()}
        if isinstance(obj, (list, tuple)):
            return [Serializer.to_dict(v) for v in obj]  # type: ignore[return-value]
        if isinstance(obj, dict):
            return {k: Serializer.to_dict(v) for k, v in obj.items()}
        if isinstance(obj, (int, float, str, bool, type(None))):
            return obj  # type: ignore[return-value]
        return str(obj)


def save_snapshot(obj: Any, filepath: str, fmt: str = "json") -> None:
    """保存快照到文件.

    Args:
        obj: 要保存的对象.
        filepath: 文件路径.
        fmt: 格式 "json" | "pickle".
    """
    if fmt == "json":
        data = Serializer.to_json(obj, indent=2)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(data)
    elif fmt == "pickle":
        data = Serializer.to_pickle(obj)
        with open(filepath, "wb") as f:
            f.write(data)
    else:
        raise ValueError(f"Unsupported format: {fmt}")
    logger.info("Snapshot saved: %s (%s)", filepath, fmt)


def load_snapshot(filepath: str, fmt: str = "json") -> Any:
    """从文件加载快照.

    Args:
        filepath: 文件路径.
        fmt: 格式 "json" | "pickle".

    Returns:
        Any: 反序列化后的对象.
    """
    if fmt == "json":
        with open(filepath, "r", encoding="utf-8") as f:
            return Serializer.from_json(f.read())
    elif fmt == "pickle":
        with open(filepath, "rb") as f:
            return Serializer.from_pickle(f.read())
    else:
        raise ValueError(f"Unsupported format: {fmt}")
