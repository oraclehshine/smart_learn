from pydantic import BaseModel, Field


class ApprovalRequest(BaseModel):
    approval_id: str
    request_id: str
    user_id: str
    operation_type: str
    operation_summary: str
    tool_name: str
    metadata: dict = Field(default_factory=dict)
