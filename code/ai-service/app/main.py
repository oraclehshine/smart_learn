from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes_approval import router as approval_router
from app.api.routes_chat import router as chat_router
from app.api.routes_health import router as health_router
from app.api.routes_mcp import router as mcp_router
from app.integrations.mcp.bootstrap import initialize_mcp_tools, shutdown_mcp_tools
from app.storage.database import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    await initialize_mcp_tools()
    try:
        yield
    finally:
        shutdown_mcp_tools()


def create_app() -> FastAPI:
    """创建并集中装配 FastAPI 应用、生命周期和各业务路由。"""

    # 所有路由在这里集中注册，避免散落在模块导入副作用中。未来如果需要增加
    # 中间件、异常处理或 CORS，也优先在这一装配入口配置。
    app = FastAPI(title="Smart Learn AI Service", lifespan=lifespan)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(health_router)
    app.include_router(chat_router, prefix="/api/ai", tags=["ai"])
    app.include_router(approval_router, prefix="/api/approval", tags=["approval"])
    app.include_router(mcp_router, prefix="/mcp", tags=["mcp"])
    return app


# ASGI Server（如 Uvicorn）导入的应用实例。
app = create_app()
