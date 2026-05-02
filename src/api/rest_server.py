# src/api/rest_server.py 片段

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import Literal

router = APIRouter(prefix="/v1/emergence", tags=["emergence"])

class EmergenceDetectRequest(BaseModel):
    """涌现检测请求."""
    system_state: dict = Field(..., description="当前系统状态快照")
    time_window: float = Field(60.0, ge=10.0, le=3600.0)
    granularity: Literal["micro", "macro", "both"] = "both"

class EmergenceDetectResponse(BaseModel):
    """涌现检测响应."""
    timestamp: str
    ei_micro: float
    ei_macro: float
    phi_approx: float
    phase_transition_detected: bool
    critical_exponent_nu: float
    order_parameter: float
    confidence: float
    alert_level: str

@router.post("/detect", response_model=EmergenceDetectResponse)
async def detect_emergence(
    request: EmergenceDetectRequest,
    detector: EmergenceDetector = Depends(get_detector),
) -> EmergenceDetectResponse:
    """执行涌现检测."""
    try:
        report = detector.detect(
            system_state=request.system_state,
            time_window=request.time_window,
            granularity=request.granularity,
        )
        return EmergenceDetectResponse(
            timestamp=report.timestamp.isoformat(),
            ei_micro=report.ei_micro,
            ei_macro=report.ei_macro,
            phi_approx=report.phi_approx,
            phase_transition_detected=report.phase_transition_detected,
            critical_exponent_nu=report.critical_exponent_nu,
            order_parameter=report.order_parameter,
            confidence=report.confidence,
            alert_level=report.alert_level.name,
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"检测失败: {exc}")
