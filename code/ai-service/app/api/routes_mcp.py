from fastapi import APIRouter

from app.config import get_settings
from app.integrations.mcp.client_manager import get_mcp_client_manager
from app.tools.registry import list_tool_names

# MCP 管理接口只暴露能力、脱敏状态和白名单 Tool 描述，不提供远程命令、
# 启动参数、环境变量值或 Secret，避免管理面成为配置泄漏入口。
router = APIRouter()


@router.get("/capabilities")
async def capabilities() -> dict[str, list[str]]:
    """返回 ai-service 当前对外能力和统一 Registry 中可调用的 Tool 名称。"""

    return {
        "capabilities": [
            "query",
            "intent_recognition",
            "agent_routing",
            "skill_dispatch",
            "tool_guard",
        ],
        "tools": list_tool_names(),
    }


@router.get("/servers")
async def servers() -> dict:
    """返回脱敏后的 MCP Server 连接状态。

    状态来自最近一次启动发现，只包含名称、传输类型、连接结果和 Tool 数量；
    不会触发新的外部连接，也不会返回 command、URL、args 或环境变量。
    """

    if not get_settings().mcp_enabled:
        return {"enabled": False, "servers": []}
    statuses = get_mcp_client_manager().list_statuses()
    return {"enabled": True, "servers": [item.model_dump() for item in statuses]}


@router.get("/tools")
async def mcp_tools() -> dict:
    """返回已通过本地白名单并完成注册的 MCP Tool 描述。

    输入 Schema 暂不通过管理接口暴露，降低接口体积；实际调用时适配器仍会使用
    完整 Schema 校验参数。风险等级用于前端或后端判断是否展示授权流程。
    """

    if not get_settings().mcp_enabled:
        return {"enabled": False, "tools": []}
    descriptors = get_mcp_client_manager().list_descriptors()
    return {
        "enabled": True,
        "tools": [
            {
                "name": item.local_name,
                "server_name": item.server_name,
                "external_name": item.external_name,
                "description": item.description,
                "risk_level": item.risk_level,
            }
            for item in descriptors
        ],
    }
