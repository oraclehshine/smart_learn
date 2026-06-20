from fastapi import APIRouter

from app.schemas.query import AnswerResponse, QueryRequest
from app.services.query_service import QueryService

router = APIRouter()


@router.post("/query", response_model=AnswerResponse)
async def query(req: QueryRequest) -> AnswerResponse:
    # AI 主入口：后端把用户问题转发到这里。
    # 路由层只负责协议接入和响应返回，不直接做意图识别、Agent 调度或数据库操作。
    return QueryService().handle_query(req)
