import json
from dataclasses import dataclass

from mcp.types import CallToolResult


@dataclass(slots=True)
class MappedMcpResult:
    """MCP SDK 结果转换后的中间对象。

    Adapter 根据 is_error 决定生成成功或失败 ToolResult；response_truncated 会进入
    metadata，方便日志和调用方知道结果不是完整内容。
    """

    data: dict
    is_error: bool
    error_message: str | None
    response_truncated: bool


def map_mcp_result(result: CallToolResult, max_response_bytes: int) -> MappedMcpResult:
    """将 MCP SDK 返回对象转换为可序列化且有大小上限的数据。

    MCP content 可能包含文本、图片、音频或资源链接，structuredContent 则可能是
    任意 JSON 对象。这里先使用 Pydantic 的 JSON 模式消除 SDK 类型，再按 UTF-8
    字节数限制数据量，避免大型网页或数据库结果挤满 Agent 上下文。
    """

    # by_alias=True 保留协议字段名称，同时兼容不同 SDK 版本的 Python 字段别名。
    raw = result.model_dump(mode="json", by_alias=True)
    content = raw.get("content") or []
    structured_content = raw.get("structuredContent") or raw.get("structured_content")
    is_error = bool(raw.get("isError") or raw.get("is_error"))
    payload = {
        "content": content,
        "structured_content": structured_content,
    }
    encoded = json.dumps(payload, ensure_ascii=False, default=str).encode("utf-8")
    truncated = len(encoded) > max_response_bytes

    if truncated:
        # 按字节截断后使用 errors="ignore" 丢弃末尾不完整 UTF-8 字符，保证结果可解码。
        # 超大结构化对象不继续传递，只保留文本化预览。
        text = encoded[:max_response_bytes].decode("utf-8", errors="ignore")
        payload = {"content_preview": text, "structured_content": None}

    error_message = None
    if is_error:
        # 优先提取 MCP TextContent 作为错误信息；没有文本时使用稳定兜底文案。
        error_message = _extract_text(content) or "MCP tool returned an error"

    return MappedMcpResult(
        data=payload,
        is_error=is_error,
        error_message=error_message,
        response_truncated=truncated,
    )


def _extract_text(content: list[dict]) -> str | None:
    """从 MCP content 列表提取所有文本块，供失败结果生成可读错误信息。"""

    parts = [str(item.get("text")) for item in content if item.get("type") == "text" and item.get("text")]
    return "\n".join(parts) or None
