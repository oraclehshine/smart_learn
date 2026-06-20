"""MCP Tool 适配器的标准结果、参数校验与敏感标记测试。"""

from mcp.types import CallToolResult, TextContent

from app.integrations.mcp.models import McpToolDescriptor
from app.tools.mcp_tool_adapter import McpToolAdapter


class FakeMcpManager:
    """不建立外部连接的测试替身，只回显 path 参数供适配层断言。"""

    def call_tool_sync(self, descriptor, arguments):
        # 返回真实 MCP SDK 类型，测试既隔离网络，又覆盖 SDK 到 ToolResult 的映射。
        return CallToolResult(
            content=[TextContent(type="text", text=arguments["path"])],
            isError=False,
        )


def test_mcp_tool_adapter_returns_standard_tool_result():
    """合法调用应返回统一 ToolResult，并携带 MCP 来源与风险元数据。"""

    descriptor = McpToolDescriptor(
        local_name="mcp.filesystem.read_text_file",
        server_name="filesystem",
        external_name="read_text_file",
        input_schema={
            "type": "object",
            "properties": {"path": {"type": "string"}},
            "required": ["path"],
        },
        risk_level="read_only",
    )
    tool = McpToolAdapter(descriptor, FakeMcpManager())

    result = tool.run({"path": "doc/test.md"})

    assert result.success is True
    assert result.tool_name == "mcp.filesystem.read_text_file"
    assert result.metadata["source"] == "mcp"
    assert result.metadata["risk_level"] == "read_only"


def test_mcp_tool_adapter_rejects_invalid_arguments():
    """缺少 Schema 必填字段时应在本地失败，且不能调用外部 Manager。"""

    descriptor = McpToolDescriptor(
        local_name="mcp.filesystem.read_text_file",
        server_name="filesystem",
        external_name="read_text_file",
        input_schema={"type": "object", "required": ["path"]},
        risk_level="read_only",
    )
    tool = McpToolAdapter(descriptor, FakeMcpManager())

    result = tool.run({})

    assert result.success is False
    assert result.error.code == "MCP_ARGUMENT_INVALID"


def test_sensitive_mcp_tool_is_marked_for_tool_guard():
    """敏感写 Tool 必须设置 is_sensitive，供 ToolGuard 触发授权流程。"""

    descriptor = McpToolDescriptor(
        local_name="mcp.filesystem.write_file",
        server_name="filesystem",
        external_name="write_file",
        risk_level="sensitive_write",
    )

    assert McpToolAdapter(descriptor, FakeMcpManager()).is_sensitive is True
