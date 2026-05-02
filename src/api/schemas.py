class ImproveRequest(BaseModel):
    """改进请求."""
    gap_vector: list[float] = Field(..., description="差距向量")
    target_dimensions: list[str] = Field(..., description="优先改进维度")
    budget_hours: float = Field(1.0, ge=0.1, le=24.0)
    max_depth: int = Field(2, ge=1, le=4)

class ImproveResponse(BaseModel):
    """改进响应."""
    improvement_id: str
    status: Literal["success", "partial", "failed", "rolled_back"]
    modifications: list[dict]
    performance_delta: float
    safety_score: float

@router.post("/improve", response_model=ImproveResponse)
async def trigger_improvement(
    request: ImproveRequest,
    improver: RecursiveImprover = Depends(get_improver),
) -> ImproveResponse:
    """触发一次改进循环."""
    # 实际实现需将 list 转换为 np.ndarray，并构造 GapAnalysis
    pass
