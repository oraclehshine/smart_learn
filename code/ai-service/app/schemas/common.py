from pydantic import BaseModel


class StandardResponse(BaseModel):
    success: bool
    code: str
    message: str
    data: dict | None = None
    request_id: str | None = None
