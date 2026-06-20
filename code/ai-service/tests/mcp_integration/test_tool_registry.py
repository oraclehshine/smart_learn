"""统一 Tool Registry 的动态 MCP 注册与按前缀清理测试。"""

from app.schemas.tool import ToolResult
from app.tools.base import BaseTool
from app.tools.registry import get_tool, list_tool_names, register_tool, unregister_tools_by_prefix


class TemporaryTool(BaseTool):
    """仅用于验证注册行为的临时 Tool，不执行任何业务逻辑。"""

    name = "mcp.test.temporary"

    def run(self, arguments: dict) -> ToolResult:
        raise NotImplementedError


def test_dynamic_mcp_tool_registration():
    """动态 Tool 应能注册、查询，并在关闭阶段按命名空间完整移除。"""

    # 测试开始和结束都清理专用前缀，避免用例重复运行时污染全局 Registry。
    unregister_tools_by_prefix("mcp.test.")
    register_tool(TemporaryTool())

    assert get_tool("mcp.test.temporary").name == "mcp.test.temporary"
    assert "mcp.test.temporary" in list_tool_names()

    unregister_tools_by_prefix("mcp.test.")
    assert "mcp.test.temporary" not in list_tool_names()
