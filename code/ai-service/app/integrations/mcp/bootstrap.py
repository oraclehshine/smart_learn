from app.config import get_settings
from app.integrations.mcp.client_manager import get_mcp_client_manager, reset_mcp_client_manager
from app.integrations.mcp.models import McpToolDescriptor
from app.tools.mcp_tool_adapter import McpToolAdapter
from app.tools.registry import register_tool, unregister_tools_by_prefix


async def initialize_mcp_tools() -> list[McpToolDescriptor]:
    """在 FastAPI 启动阶段发现白名单 MCP Tool，并注册为项目内部 Tool。

    此函数是 MCP 子系统的启动入口。全局开关关闭时不会读取 Server 配置、启动
    stdio 子进程或建立远程连接；开关启用后，Manager 会逐个发现 Server 能力，
    然后把通过本地白名单的 Tool 包装成 ``McpToolAdapter``。

    注册前先清理旧的 ``mcp.`` 前缀项，可以兼容测试重载和开发阶段重复初始化，
    同时不会影响 ``generate_document`` 等项目原生 Tool。
    """

    if not get_settings().mcp_enabled:
        return []

    # Manager 是进程级单例，集中保存发现快照和 Server 状态。
    manager = get_mcp_client_manager()
    descriptors = await manager.discover_tools()

    # 发现结果是一次完整快照：先移除旧适配器，再注册本次有效结果，避免已下线
    # 的第三方 Tool 残留在 Registry 中继续被 Skill 调用。
    unregister_tools_by_prefix("mcp.")
    for descriptor in descriptors:
        register_tool(McpToolAdapter(descriptor, manager))
    return descriptors


def shutdown_mcp_tools() -> None:
    """释放动态 Tool 和 MCP 后台运行时，供 FastAPI 关闭阶段调用。"""

    # 先停止对外暴露 Tool，再关闭 Manager 的异步运行线程，避免关闭过程中产生新调用。
    unregister_tools_by_prefix("mcp.")
    reset_mcp_client_manager()
