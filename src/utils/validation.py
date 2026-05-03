"""输入验证装饰器.

为 REST API 和内部模块提供参数类型/范围/结构校验，防止脏数据进入核心循环.

References:
    [DEV_SPEC §1.1] 项目结构 - utils/validation.py
"""

from __future__ import annotations

import functools
import logging
from typing import Any, Callable, TypeVar

logger = logging.getLogger(__name__)
F = TypeVar("F", bound=Callable[..., Any])


def validate_type(*expected_types: type) -> Callable[[F], F]:
    """类型验证装饰器.

    确保被装饰函数的参数类型匹配预期.

    Example:
        @validate_type(int, str)
        def foo(a: int, b: str) -> None: ...
    """
    def decorator(func: F) -> F:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            for i, (arg, expected) in enumerate(zip(args, expected_types)):
                if not isinstance(arg, expected):
                    raise TypeError(
                        f"{func.__name__} arg {i}: expected {expected.__name__}, got {type(arg).__name__}"
                    )
            return func(*args, **kwargs)
        return wrapper  # type: ignore[return-value]
    return decorator


def validate_range(**bounds: tuple[float, float]) -> Callable[[F], F]:
    """范围验证装饰器.

    确保关键字参数在指定范围内.

    Example:
        @validate_range(temperature=(0.0, 2.0))
        def infer(temperature: float = 1.0) -> None: ...
    """
    def decorator(func: F) -> F:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            for key, (low, high) in bounds.items():
                if key in kwargs:
                    val = kwargs[key]
                    if not (low <= val <= high):
                        raise ValueError(
                            f"{func.__name__}: {key}={val} out of range [{low}, {high}]"
                        )
            return func(*args, **kwargs)
        return wrapper  # type: ignore[return-value]
    return decorator


def validate_non_empty(*fields: str) -> Callable[[F], F]:
    """非空验证装饰器.

    确保指定关键字参数非空.

    Example:
        @validate_non_empty("prompt")
        def generate(prompt: str = "") -> None: ...
    """
    def decorator(func: F) -> F:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            for field in fields:
                if field in kwargs and not kwargs[field]:
                    raise ValueError(f"{func.__name__}: {field} cannot be empty")
            return func(*args, **kwargs)
        return wrapper  # type: ignore[return-value]
    return decorator


def validate_dict_schema(schema: dict[str, type]) -> Callable[[F], F]:
    """字典结构验证装饰器.

    确保传入的字典参数符合预期结构.

    Example:
        @validate_dict_schema({"name": str, "age": int})
        def process(data: dict[str, Any]) -> None: ...
    """
    def decorator(func: F) -> F:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            data = kwargs.get("data") or (args[0] if args else None)
            if not isinstance(data, dict):
                raise TypeError(f"{func.__name__}: expected dict, got {type(data).__name__}")
            for key, expected_type in schema.items():
                if key not in data:
                    raise KeyError(f"{func.__name__}: missing required key '{key}'")
                if not isinstance(data[key], expected_type):
                    raise TypeError(
                        f"{func.__name__}: '{key}' expected {expected_type.__name__}, got {type(data[key]).__name__}"
                    )
            return func(*args, **kwargs)
        return wrapper  # type: ignore[return-value]
    return decorator
