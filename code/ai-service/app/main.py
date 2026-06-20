from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes_approval import router as approval_router
from app.api.routes_chat import router as chat_router
from app.api.routes_health import router as health_router
from app.api.routes_mcp import router as mcp_router
from app.integrations.mcp.bootstrap import initialize_mcp_tools, shutdown_mcp_tools


@asynccontextmanager
async def lifespan(app: FastAPI):
    """管理与 FastAPI 进程同生命周期的 MCP 动态能力。"""

    # MCP 默认关闭；启用后才在应用启动阶段连接配置中的 Server、发现 Tool，
    # 并把白名单能力注册到统一 Registry。初始化失败由 Manager 按 Server 隔离，
    # 不会阻止 ai-service 的原生接口启动。
    await initialize_mcp_tools()
    try:
        yield
    finally:
        # 即使应用处理请求时异常退出，也要移除动态 Tool 并停止后台事件循环。
        shutdown_mcp_tools()


def create_app() -> FastAPI:
    """创建并集中装配 FastAPI 应用、生命周期和各业务路由。"""

    # 所有路由在这里集中注册，避免散落在模块导入副作用中。未来如果需要增加
    # 中间件、异常处理或 CORS，也优先在这一装配入口配置。
    app = FastAPI(title="Smart Learn AI Service", lifespan=lifespan)
    app.include_router(health_router)
    app.include_router(chat_router, prefix="/api/ai", tags=["ai"])
    app.include_router(approval_router, prefix="/api/approval", tags=["approval"])
    app.include_router(mcp_router, prefix="/mcp", tags=["mcp"])
    return app


# ASGI Server（如 Uvicorn）导入的应用实例。
app = create_app()
