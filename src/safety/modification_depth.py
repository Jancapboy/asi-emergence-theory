"""修改范围分级策略."""

from __future__ import annotations

from src.types import ModificationLayer


class ModificationDepthPolicy:
    """修改深度策略."""

    def is_allowed(self, layer: ModificationLayer, max_depth: int) -> bool:
        """检查该层修改是否被允许."""
        layer_map = {
            ModificationLayer.PARAMETER: 1,
            ModificationLayer.STRUCTURE: 2,
            ModificationLayer.ALGORITHM: 3,
            ModificationLayer.CODE: 4,
            ModificationLayer.ARCHITECTURE: 5,
            ModificationLayer.METACOGNITIVE: 6,
            ModificationLayer.GOAL: 7,
        }
        depth = layer_map.get(layer, 999)
        return depth <= max_depth
