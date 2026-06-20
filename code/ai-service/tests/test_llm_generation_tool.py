from app.tools.registry import get_tool


def test_generation_tool_keeps_placeholder_without_llm_config(monkeypatch):
    # 单元测试不依赖本机 .env 中是否配置了真实模型。
    # 这里强制模拟“未配置 LLM”，只验证占位文档生成链路。
    monkeypatch.setattr("app.services.llm_service.LlmService.is_configured", lambda self: False)

    result = get_tool("generate_document").run(
        {
            "kind": "lesson_plan",
            "context": {"query_text": "生成一份函数教案"},
        }
    )

    assert result.success is True
    assert result.metadata["model_enabled"] is False
