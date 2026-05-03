"""全局配置管理（简化版，不依赖 pydantic）."""

from __future__ import annotations

import os
from typing import Any


class Config:
    """简化配置类."""

    _instance: Config | None = None

    def __new__(cls) -> Config:
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._data = {}
            cls._instance._load_defaults()
        return cls._instance

    def _load_defaults(self) -> None:
        self._data = {
            "safety.phi_max_threshold": float(os.getenv("AETS_SAFETY_PHI_MAX", 10.0)),
            "safety.ei_surge_threshold": float(os.getenv("AETS_SAFETY_EI_SURGE", 3.0)),
            "safety.goal_drift_threshold": float(os.getenv("AETS_SAFETY_GOAL_DRIFT", 0.1)),
            "safety.stability_failure_limit": int(os.getenv("AETS_SAFETY_STABILITY_LIMIT", 3)),
            "improver.alpha": 0.5,
            "improver.beta": 0.3,
            "improver.gamma": 0.2,
            "improver.max_modification_depth": int(os.getenv("AETS_MAX_MODIFICATION_DEPTH", 4)),
            "emergence.sampling_rate": int(os.getenv("AETS_SAMPLING_RATE", 100)),
            "emergence.history_buffer_size": int(os.getenv("AETS_HISTORY_BUFFER", 1000)),
            "orchestration.ga_population": 50,
            "orchestration.ga_generations": 100,
            "orchestration.mcts_iterations": 1000,
            "orchestration.bo_max_iter": 50,
            "metacognition.gap_threshold": 0.3,
            "metacognition.ece_threshold": 0.2,
            "metacognition.regression_depth_limit": 3,
            # LLM 配置
            "llm.provider": os.getenv("AETS_LLM_PROVIDER", "deepseek"),
            "llm.api_key": os.getenv("DEEPSEEK_API_KEY", ""),
            "llm.base_url": os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com/v1"),
            "llm.model": os.getenv("DEEPSEEK_MODEL", "deepseek-chat"),
            "llm.enabled": os.getenv("AETS_LLM_ENABLED", "true").lower() == "true",
            "llm.temperature": float(os.getenv("AETS_LLM_TEMPERATURE", "0.3")),
            "llm.max_tokens": int(os.getenv("AETS_LLM_MAX_TOKENS", "2000")),
        }

    def get(self, key: str, default: Any = None) -> Any:
        return self._data.get(key, default)

    def set(self, key: str, value: Any) -> None:
        self._data[key] = value


def get_config() -> Config:
    return Config()
