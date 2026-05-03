"""FastAPI 中间件.

JWT 认证、速率限制（Rate Limiting）、请求日志、CORS 与安全响应头.

References:
    [DEV_SPEC §1.1] 项目结构 - api/middleware.py
"""

from __future__ import annotations

import logging
import time
from typing import Any, Callable

logger = logging.getLogger(__name__)


class AuthenticationMiddleware:
    """JWT 认证中间件（简化版）.

    验证请求头中的 Bearer Token.
    """

    def __init__(self, secret_key: str = "aets-default-secret") -> None:
        self._secret_key = secret_key
        self._tokens: set[str] = set()  # 简化：内存中的有效 token 集合

    def add_token(self, token: str) -> None:
        """添加有效 token."""
        self._tokens.add(token)

    def remove_token(self, token: str) -> None:
        """移除 token."""
        self._tokens.discard(token)

    def verify(self, auth_header: str | None) -> bool:
        """验证 Authorization 头.

        Args:
            auth_header: "Bearer <token>" 或 None.

        Returns:
            bool: 是否通过验证.
        """
        if not auth_header or not auth_header.startswith("Bearer "):
            return False
        token = auth_header[7:]
        return token in self._tokens


class RateLimiter:
    """速率限制器.

    基于滑动窗口的简易限流.
    """

    def __init__(self, max_requests: int = 100, window_seconds: int = 60) -> None:
        self._max_requests = max_requests
        self._window = window_seconds
        self._requests: dict[str, list[float]] = {}  # client_id -> timestamps

    def is_allowed(self, client_id: str) -> bool:
        """检查客户端是否允许继续请求.

        Args:
            client_id: 客户端标识（IP 或 API Key）.

        Returns:
            bool: True = 允许，False = 拒绝（超限）.
        """
        now = time.time()
        timestamps = self._requests.get(client_id, [])
        # 清理过期请求
        valid = [t for t in timestamps if now - t < self._window]
        self._requests[client_id] = valid

        if len(valid) >= self._max_requests:
            logger.warning("Rate limit exceeded: %s (%d/%d)", client_id, len(valid), self._max_requests)
            return False

        valid.append(now)
        return True

    def get_status(self, client_id: str) -> dict[str, Any]:
        """获取客户端限流状态."""
        now = time.time()
        timestamps = self._requests.get(client_id, [])
        valid = [t for t in timestamps if now - t < self._window]
        return {
            "current": len(valid),
            "limit": self._max_requests,
            "remaining": max(0, self._max_requests - len(valid)),
            "reset_at": min(valid) + self._window if valid else now,
        }


class LoggingMiddleware:
    """请求日志中间件.

    记录请求方法、路径、耗时、状态码.
    """

    @staticmethod
    def log_request(
        method: str,
        path: str,
        status_code: int,
        duration_ms: float,
        client_id: str = "",
    ) -> None:
        """记录请求日志."""
        logger.info(
            "API %s %s | %d | %.1fms | client=%s",
            method,
            path,
            status_code,
            duration_ms,
            client_id,
        )


class SecurityHeadersMiddleware:
    """安全响应头中间件.

    添加 CORS、CSP、HSTS 等安全头.
    """

    DEFAULT_HEADERS: dict[str, str] = {
        "X-Content-Type-Options": "nosniff",
        "X-Frame-Options": "DENY",
        "X-XSS-Protection": "1; mode=block",
        "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
        "Referrer-Policy": "strict-origin-when-cross-origin",
    }

    def __init__(self, allowed_origins: list[str] | None = None) -> None:
        self._allowed_origins = allowed_origins or ["*"]

    def get_headers(self, origin: str | None = None) -> dict[str, str]:
        """获取安全响应头.

        Args:
            origin: 请求来源.

        Returns:
            dict: 响应头字典.
        """
        headers = self.DEFAULT_HEADERS.copy()
        if origin and (origin in self._allowed_origins or "*" in self._allowed_origins):
            headers["Access-Control-Allow-Origin"] = origin
            headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS"
            headers["Access-Control-Allow-Headers"] = "Authorization, Content-Type"
        return headers


class MiddlewareStack:
    """中间件栈.

    组合认证、限流、日志、安全头.
    """

    def __init__(self) -> None:
        self.auth = AuthenticationMiddleware()
        self.rate_limiter = RateLimiter()
        self.logger = LoggingMiddleware()
        self.security = SecurityHeadersMiddleware()

    def process_request(
        self,
        method: str,
        path: str,
        auth_header: str | None,
        client_id: str,
    ) -> tuple[bool, int, str]:
        """处理请求，依次通过各中间件.

        Returns:
            Tuple[bool, int, str]: (是否允许, HTTP 状态码, 原因).
        """
        # 1. 认证
        if not self.auth.verify(auth_header):
            return False, 401, "Unauthorized"

        # 2. 限流
        if not self.rate_limiter.is_allowed(client_id):
            return False, 429, "Too Many Requests"

        # 3. 日志将在响应后记录
        return True, 200, "OK"

    def process_response(
        self,
        method: str,
        path: str,
        status_code: int,
        duration_ms: float,
        client_id: str,
        origin: str | None = None,
    ) -> dict[str, str]:
        """处理响应，添加日志和安全头.

        Returns:
            dict: 响应头.
        """
        self.logger.log_request(method, path, status_code, duration_ms, client_id)
        return self.security.get_headers(origin)
