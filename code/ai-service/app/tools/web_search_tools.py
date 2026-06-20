from uuid import uuid4

import requests

from app.config import get_settings
from app.schemas.tool import ToolError, ToolResult
from app.tools.base import BaseTool


class TavilyWebSearchTool(BaseTool):
    """基于 Tavily API 的 Web Search Tool。

    设计位置：
    - Tool 层只负责执行“搜索”这个底层动作；
    - 是否调用搜索、搜索结果如何进入教案/组卷流程，应由 Skill 或 Agent 决定；
    - Tool 统一返回 ToolResult，方便上层记录 tool_calls 和业务过程日志。

    安全说明：
    - Tavily API Key 不写入源码；
    - 通过 AI_SERVICE_TAVILY_API_KEY 环境变量读取；
    - 搜索属于外部网络调用，当前默认不标记为敏感操作；
    - 如果后续查询内容可能包含学生隐私，可在 ToolGuard 中按参数升级为敏感操作。
    """

    name = "web_search"
    is_sensitive = False

    def run(self, arguments: dict) -> ToolResult:
        """执行 Tavily 搜索并返回统一 ToolResult。

        arguments 支持字段：
        - query: 搜索关键词，必填；
        - max_results: 返回结果数量，默认 5；
        - search_depth: Tavily 搜索深度，默认 basic，可选 advanced；
        - include_answer: 是否让 Tavily 返回摘要答案，默认 True；
        - include_raw_content: 是否返回网页原始内容，默认 False。
        """

        query = str(arguments.get("query", "")).strip()
        if not query:
            return ToolResult(
                tool_call_id=str(uuid4()),
                tool_name=self.name,
                success=False,
                status="failed",
                error=ToolError(code="INVALID_ARGUMENT", message="query is required", retryable=False),
                metadata={"is_sensitive": self.is_sensitive},
            )

        settings = get_settings()
        if not settings.tavily_api_key:
            return ToolResult(
                tool_call_id=str(uuid4()),
                tool_name=self.name,
                success=False,
                status="failed",
                error=ToolError(
                    code="MISSING_TAVILY_API_KEY",
                    message="AI_SERVICE_TAVILY_API_KEY is not configured",
                    retryable=False,
                ),
                metadata={"is_sensitive": self.is_sensitive},
            )

        payload = {
            "api_key": settings.tavily_api_key,
            "query": query,
            "max_results": int(arguments.get("max_results", 5)),
            "search_depth": arguments.get("search_depth", "basic"),
            "include_answer": bool(arguments.get("include_answer", True)),
            "include_raw_content": bool(arguments.get("include_raw_content", False)),
        }

        try:
            response = requests.post(settings.tavily_search_url, json=payload, timeout=20)
            response.raise_for_status()
            body = response.json()
        except requests.Timeout:
            return ToolResult(
                tool_call_id=str(uuid4()),
                tool_name=self.name,
                success=False,
                status="failed",
                error=ToolError(code="TAVILY_TIMEOUT", message="Tavily search request timed out", retryable=True),
                metadata={"is_sensitive": self.is_sensitive},
            )
        except requests.RequestException as exc:
            return ToolResult(
                tool_call_id=str(uuid4()),
                tool_name=self.name,
                success=False,
                status="failed",
                error=ToolError(code="TAVILY_REQUEST_FAILED", message=str(exc), retryable=True),
                metadata={"is_sensitive": self.is_sensitive},
            )

        # 只保留上层常用字段，避免把 Tavily 原始响应完整扩散到 Agent 上下文。
        # 如果后续需要更丰富字段，可以在 data.raw_response 中按需扩展。
        results = [
            {
                "title": item.get("title"),
                "url": item.get("url"),
                "content": item.get("content"),
                "score": item.get("score"),
            }
            for item in body.get("results", [])
        ]

        return ToolResult(
            tool_call_id=str(uuid4()),
            tool_name=self.name,
            success=True,
            status="executed",
            data={
                "query": query,
                "answer": body.get("answer"),
                "results": results,
            },
            metadata={
                "is_sensitive": self.is_sensitive,
                "data_source": "tavily",
                "result_count": len(results),
            },
        )
