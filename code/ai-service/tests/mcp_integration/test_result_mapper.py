"""MCP SDK 结果到项目中间结果的映射与响应限流测试。"""

from mcp.types import CallToolResult, TextContent

from app.integrations.mcp.result_mapper import map_mcp_result


def test_map_mcp_text_result():
    """普通 TextContent 应保留内容、成功状态和未截断标记。"""

    result = CallToolResult(content=[TextContent(type="text", text="hello")], isError=False)

    mapped = map_mcp_result(result, max_response_bytes=1024)

    assert mapped.is_error is False
    assert mapped.data["content"][0]["text"] == "hello"
    assert mapped.response_truncated is False


def test_map_mcp_result_truncates_large_payload():
    """超过字节上限的外部响应应转换为有限预览，不能完整进入 Agent 上下文。"""

    result = CallToolResult(content=[TextContent(type="text", text="x" * 4096)], isError=False)

    mapped = map_mcp_result(result, max_response_bytes=1024)

    assert mapped.response_truncated is True
    assert "content_preview" in mapped.data
