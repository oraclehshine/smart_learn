from app.tools.registry import get_tool


def test_web_search_requires_query():
    result = get_tool("web_search").run({})

    assert result.success is False
    assert result.status == "failed"
    assert result.error is not None
    assert result.error.code == "INVALID_ARGUMENT"
