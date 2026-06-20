from app.tools.registry import get_tool


def test_generate_document_tool_returns_standard_result(monkeypatch):
    # 这个测试关注 ToolResult 标准结构，不做真实模型请求。
    monkeypatch.setattr("app.services.llm_service.LlmService.is_configured", lambda self: False)

    result = get_tool("generate_document").run({"kind": "lesson_plan", "context": {"query_text": "hello"}})

    assert result.success is True
    assert result.status == "executed"
    assert result.tool_name == "generate_document"
