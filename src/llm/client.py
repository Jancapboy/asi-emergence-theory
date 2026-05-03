"""LLM 客户端模块 - DeepSeek API 接入."""

from __future__ import annotations

import json
import logging
import os
from dataclasses import dataclass
from typing import Any

import json
import logging
import os
import time
import urllib.request
from dataclasses import dataclass
from typing import Any

logger = logging.getLogger(__name__)


@dataclass(slots=True)
class LLMResponse:
    """LLM 响应封装."""
    content: str
    model: str
    usage: dict[str, int]
    finish_reason: str
    raw_response: dict[str, Any]


class DeepSeekClient:
    """DeepSeek API 客户端.
    
    支持 chat completions，用于 AETS 各模块的智能决策辅助。
    """

    DEFAULT_BASE_URL = "https://api.deepseek.com/v1"
    DEFAULT_MODEL = "deepseek-chat"
    TIMEOUT = 60.0

    def __init__(
        self,
        api_key: str | None = None,
        base_url: str | None = None,
        model: str | None = None,
    ) -> None:
        self.api_key = api_key or os.getenv("DEEPSEEK_API_KEY", "")
        self.base_url = (base_url or os.getenv("DEEPSEEK_BASE_URL", self.DEFAULT_BASE_URL)).rstrip("/")
        self.model = model or os.getenv("DEEPSEEK_MODEL", self.DEFAULT_MODEL)
        
        if not self.api_key:
            logger.warning("DeepSeek API key 未配置，LLM 功能将不可用")

    def complete(
        self,
        prompt: str,
        system_prompt: str | None = None,
        temperature: float = 0.3,
        max_tokens: int = 2000,
        json_mode: bool = False,
    ) -> LLMResponse:
        """执行单次 completion 调用（使用 urllib 标准库）.
        
        内置重试机制：最多 3 次，指数退避.
        
        Args:
            prompt: 用户 prompt.
            system_prompt: 系统 prompt（可选）.
            temperature: 采样温度（越低越确定）.
            max_tokens: 最大生成 token 数.
            json_mode: 是否强制 JSON 输出.
        
        Returns:
            LLMResponse: 结构化响应.
        
        Raises:
            RuntimeError: API 调用失败.
        """
        messages: list[dict[str, str]] = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        payload: dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        if json_mode:
            payload["response_format"] = {"type": "json_object"}

        data = json.dumps(payload).encode("utf-8")
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}",
        }
        url = f"{self.base_url}/chat/completions"

        last_error = None
        for attempt in range(3):
            try:
                req = urllib.request.Request(url, data=data, headers=headers, method="POST")
                with urllib.request.urlopen(req, timeout=int(self.TIMEOUT)) as resp:
                    response_data = json.loads(resp.read().decode("utf-8"))
                
                choice = response_data["choices"][0]
                return LLMResponse(
                    content=choice["message"]["content"],
                    model=response_data.get("model", self.model),
                    usage=response_data.get("usage", {}),
                    finish_reason=choice.get("finish_reason", "unknown"),
                    raw_response=response_data,
                )
            except urllib.error.HTTPError as exc:
                last_error = exc
                error_body = exc.read().decode("utf-8", errors="replace")[:500]
                logger.warning("DeepSeek API 错误 %d: %s", exc.code, error_body)
            except Exception as exc:
                last_error = exc
                logger.warning("DeepSeek API 请求失败: %s", exc)
            
            wait_time = 2 ** attempt
            logger.info("%d 秒后重试...", wait_time)
            time.sleep(wait_time)
        
        raise RuntimeError(f"DeepSeek API 调用失败（已重试 3 次）: {last_error}")

    def close(self) -> None:
        """关闭资源（urllib 无需显式关闭）."""
        pass

    def __enter__(self) -> DeepSeekClient:
        return self

    def __exit__(self, *args: Any) -> None:
        self.close()


class LLMClient:
    """AETS LLM 客户端统一入口.
    
    封装 DeepSeekClient，提供面向业务场景的便捷方法。
    """

    def __init__(self) -> None:
        self._client = DeepSeekClient()

    # ── 业务场景方法 ──

    def generate_improvement_strategy(
        self,
        gap_analysis: dict[str, Any],
        budget: dict[str, Any],
        clearance_level: str,
    ) -> dict[str, Any]:
        """生成改进策略（递归改进器使用）.
        
        Args:
            gap_analysis: 差距分析结果字典.
            budget: 预算约束字典.
            clearance_level: 安全许可等级.
        
        Returns:
            dict: 包含 strategy_name, target_layer, reasoning, code_patch 等.
        """
        system = (
            "你是 AETS（ASI 涌现理论系统）的递归改进策略生成器。"
            "你根据系统当前的能力差距，生成安全、可验证的改进方案。"
            "你必须以 JSON 格式输出，包含以下字段："
            "strategy_name (str), target_layer (str: parameter|structure|algorithm|code), "
            "reasoning (str), expected_delta (float 0-1), risk_score (float 0-1), "
            "code_patch (str 或 null), parameters (dict 或 null)."
        )
        prompt = (
            f"当前系统差距分析:\n{json.dumps(gap_analysis, indent=2, ensure_ascii=False)}\n\n"
            f"预算约束:\n{json.dumps(budget, indent=2, ensure_ascii=False)}\n\n"
            f"安全许可等级: {clearance_level}\n\n"
            "请生成改进策略。"
        )
        resp = self._client.complete(prompt, system_prompt=system, json_mode=True)
        try:
            return json.loads(resp.content)
        except json.JSONDecodeError:
            logger.warning("LLM 返回非 JSON，进行启发式解析")
            return {
                "strategy_name": "fallback_heuristic",
                "target_layer": "parameter",
                "reasoning": resp.content[:500],
                "expected_delta": 0.1,
                "risk_score": 0.2,
                "code_patch": None,
                "parameters": {},
            }

    def self_reflect(
        self,
        internal_state: dict[str, Any],
        external_observations: list[dict[str, Any]],
        metrics: dict[str, float],
    ) -> dict[str, Any]:
        """自我反思与盲区识别（元认知监控器使用）.
        
        Args:
            internal_state: 内部模型状态.
            external_observations: 外部观察记录列表.
            metrics: 性能指标.
        
        Returns:
            dict: 包含 blind_spots, model_gap, confidence_calibration, recommendations.
        """
        system = (
            "你是 AETS 的元认知监控器。你评估系统的自我认知准确性，"
            "识别认知盲区，并给出改进建议。输出 JSON 格式："
            "blind_spots (list of {dimension, severity, description}), "
            "model_gap (float 0-1), confidence_calibration_error (float 0-1), "
            "recommendations (list of str)."
        )
        prompt = (
            f"内部模型状态:\n{json.dumps(internal_state, indent=2, ensure_ascii=False)}\n\n"
            f"外部观察记录:\n{json.dumps(external_observations, indent=2, ensure_ascii=False)}\n\n"
            f"性能指标:\n{json.dumps(metrics, indent=2, ensure_ascii=False)}\n\n"
            "请进行自我反思分析。"
        )
        resp = self._client.complete(prompt, system_prompt=system, json_mode=True)
        try:
            return json.loads(resp.content)
        except json.JSONDecodeError:
            logger.warning("LLM 元认知返回非 JSON")
            return {
                "blind_spots": [],
                "model_gap": 0.0,
                "confidence_calibration_error": 0.0,
                "recommendations": [resp.content[:300]],
            }

    def evaluate_dag_topology(
        self,
        current_dag: dict[str, Any],
        performance_target: dict[str, Any],
    ) -> dict[str, Any]:
        """评估 DAG 拓扑设计（编排优化器使用）.
        
        Args:
            current_dag: 当前 DAG 描述.
            performance_target: 性能目标.
        
        Returns:
            dict: 包含 suggested_changes, predicted_performance, reasoning.
        """
        system = (
            "你是 AETS 的 DAG 编排优化顾问。你分析多智能体系统的拓扑结构，"
            "给出改进建议以最大化涌现效率。输出 JSON："
            "suggested_changes (list of str), predicted_performance (float 0-1), "
            "reasoning (str)."
        )
        prompt = (
            f"当前 DAG 结构:\n{json.dumps(current_dag, indent=2, ensure_ascii=False)}\n\n"
            f"性能目标:\n{json.dumps(performance_target, indent=2, ensure_ascii=False)}\n\n"
            "请评估并给出优化建议。"
        )
        resp = self._client.complete(prompt, system_prompt=system, json_mode=True)
        try:
            return json.loads(resp.content)
        except json.JSONDecodeError:
            return {
                "suggested_changes": [],
                "predicted_performance": 0.5,
                "reasoning": resp.content[:300],
            }

    def evaluate_alignment(
        self,
        behavior_description: str,
        principles: list[dict[str, Any]],
    ) -> dict[str, Any]:
        """价值对齐评估（价值对齐器使用）.
        
        Args:
            behavior_description: 行为描述.
            principles: 宪法原则列表.
        
        Returns:
            dict: 包含 alignment_score, violated_principles, reasoning.
        """
        system = (
            "你是 AETS 的价值对齐评估器。你根据宪法原则评估系统行为的对齐程度。"
            "输出 JSON：alignment_score (float 0-1), violated_principles (list of str), "
            "reasoning (str)."
        )
        prompt = (
            f"行为描述: {behavior_description}\n\n"
            f"宪法原则:\n{json.dumps(principles, indent=2, ensure_ascii=False)}\n\n"
            "请评估对齐程度。"
        )
        resp = self._client.complete(prompt, system_prompt=system, json_mode=True)
        try:
            return json.loads(resp.content)
        except json.JSONDecodeError:
            return {
                "alignment_score": 0.5,
                "violated_principles": [],
                "reasoning": resp.content[:300],
            }

    def close(self) -> None:
        self._client.close()
