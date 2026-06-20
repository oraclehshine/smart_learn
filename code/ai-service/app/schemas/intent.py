from pydantic import BaseModel


class PromptExtractionResult(BaseModel):
    raw_prompt: str
    extracted_prompt: str
    keywords: list[str] = []
    related_asset_ids: list[str] = []


class RouteAdvice(BaseModel):
    target_agent: str
    fallback_agent: str | None = None
    need_clarification: bool = False


class IntentRecognitionResult(BaseModel):
    intent_type: str
    confidence: float
    route_advice: RouteAdvice
    reason: str | None = None
