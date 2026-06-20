from pydantic import BaseModel, Field


class QueryRequest(BaseModel):
    user_id: str
    session_id: str | None = None
    query_text: str
    stream: bool = False
    context: dict = Field(default_factory=dict)


class AnswerResponse(BaseModel):
    request_id: str
    answer_id: str | None = None
    success: bool
    code: str
    message: str
    data: dict | None = None
