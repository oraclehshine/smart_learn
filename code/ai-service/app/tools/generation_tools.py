from uuid import uuid4

import requests

from app.schemas.tool import ToolError, ToolResult
from app.services.llm_service import LlmService
from app.tools.base import BaseTool


class GenerateDocumentTool(BaseTool):
    """文档生成 Tool。

    这个 Tool 是教案、试卷、总结等文本生成能力的底层执行器。
    它优先使用 LlmService 调用配置好的 deepseeek-ve-pro 模型；
    如果模型配置不完整，则返回占位内容，保证项目骨架仍然可运行。
    """

    name = "generate_document"
    is_sensitive = False

    def run(self, arguments: dict) -> ToolResult:
        """执行文档生成。

        arguments:
        - kind: 生成类型，例如 lesson_plan、paper、summary；
        - context.query_text: 用户原始需求；
        - context.intent/context.asset_ids: 后续可用于补充生成上下文。
        """

        kind = arguments.get("kind", "document")
        context = arguments.get("context", {})
        query_text = context.get("query_text", "")

        llm = LlmService()
        if llm.is_configured():
            try:
                content = llm.generate_text(
                    prompt=f"请根据以下用户需求生成 {kind} 内容：\n{query_text}",
                    system_prompt="你是智能学习平台的教学内容生成助手，输出结构清晰、可直接用于教学场景。",
                )
            except requests.RequestException as exc:
                return ToolResult(
                    tool_call_id=str(uuid4()),
                    tool_name=self.name,
                    success=False,
                    status="failed",
                    data=None,
                    error=ToolError(code="LLM_REQUEST_FAILED", message=str(exc), retryable=True),
                    metadata={"is_sensitive": self.is_sensitive, "model_enabled": True},
                )
        else:
            # 未配置模型时保留占位结果，方便本地开发先跑通 Agent/Skill/Tool 链路。
            content = query_text

        return ToolResult(
            tool_call_id=str(uuid4()),
            tool_name=self.name,
            success=True,
            status="executed",
            data={
                "kind": kind,
                "title": f"Generated {kind}",
                "content": content,
            },
            metadata={"is_sensitive": self.is_sensitive, "model_enabled": llm.is_configured()},
        )
