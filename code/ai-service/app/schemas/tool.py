from pydantic import BaseModel, Field


class ToolError(BaseModel):
    code: str
    message: str
    retryable: bool = False


class ToolCost(BaseModel):
    duration_ms: int = 0
    retry_count: int = 0


class ToolResult(BaseModel):
    tool_call_id: str
    tool_name: str
    success: bool
    status: str
    data: dict | None = None
    error: ToolError | None = None
    cost: ToolCost = Field(default_factory=ToolCost)
    metadata: dict = Field(default_factory=dict)
