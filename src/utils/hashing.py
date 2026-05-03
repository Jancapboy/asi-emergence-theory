"""完整性哈希工具.

为代码补丁、模型权重、审计日志生成防篡改指纹，
供 SafetyGuardian 验证代码未被非法修改.

References:
    [DEV_SPEC §1.1] 项目结构 - utils/hashing.py
"""

from __future__ import annotations

import hashlib
import logging
from typing import Any

logger = logging.getLogger(__name__)


def compute_sha256(data: bytes | str) -> str:
    """计算 SHA-256 哈希.

    Args:
        data: 要哈希的数据.

    Returns:
        str: 十六进制哈希字符串.
    """
    if isinstance(data, str):
        data = data.encode("utf-8")
    return hashlib.sha256(data).hexdigest()


def compute_md5(data: bytes | str) -> str:
    """计算 MD5 哈希（快速校验，非安全）."""
    if isinstance(data, str):
        data = data.encode("utf-8")
    return hashlib.md5(data).hexdigest()


def hash_object(obj: Any, algorithm: str = "sha256") -> str:
    """对任意 Python 对象计算哈希.

    使用 JSON 序列化后哈希，确保一致性.

    Args:
        obj: 任意对象.
        algorithm: "sha256" | "md5".

    Returns:
        str: 哈希值.
    """
    import json
    try:
        text = json.dumps(obj, sort_keys=True, ensure_ascii=False, default=str)
    except Exception:
        text = str(obj)
    return compute_sha256(text) if algorithm == "sha256" else compute_md5(text)


def verify_integrity(data: bytes | str, expected_hash: str) -> bool:
    """验证数据完整性.

    Args:
        data: 原始数据.
        expected_hash: 预期的 SHA-256 哈希.

    Returns:
        bool: 是否匹配.
    """
    actual = compute_sha256(data)
    if actual != expected_hash:
        logger.warning("Integrity check FAILED: expected %s, got %s", expected_hash, actual)
        return False
    logger.debug("Integrity check passed")
    return True


def hash_file(filepath: str, algorithm: str = "sha256", block_size: int = 65536) -> str:
    """计算文件哈希.

    Args:
        filepath: 文件路径.
        algorithm: "sha256" | "md5".
        block_size: 分块大小.

    Returns:
        str: 哈希值.
    """
    hasher = hashlib.sha256() if algorithm == "sha256" else hashlib.md5()
    with open(filepath, "rb") as f:
        while chunk := f.read(block_size):
            hasher.update(chunk)
    return hasher.hexdigest()
