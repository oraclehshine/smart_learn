"""Mermaid diagram generation tool for knowledge mind maps."""

from uuid import uuid4

import requests

from app.schemas.tool import ToolError, ToolResult
from app.services.llm_service import LlmService
from app.tools.base import BaseTool


MINDMAP_SYSTEM_PROMPT = """\
你是数学知识思维导图生成助手。根据提供的知识点内容，生成 mermaid mindmap 语法。

要求：
1. 根节点为知识点名称，用 (( )) 包裹
2. 第二层为主要分类（定义、性质、公式、方法、应用等）
3. 第三层为具体要点（每条 5-15 字，简洁准确）
4. 使用标准 mermaid mindmap 语法，缩进用 2 空格
5. 仅输出 mermaid 代码块，不要额外解释

**关键约束：**
- 节点文字中不要使用括号 ()、单引号 '、尖括号 <>、等号 = 等特殊字符
- 数学公式用中文描述代替，如「导数大于零」而非「f'(x)>0」，「构造函数 gx=fx-kx」而非「g(x)=f(x)-kx」
- 如果必须使用数学符号，将整个节点文字用双引号包裹，如 "f'(x)>0"
- 所有标点使用中文全角标点

输出格式示例：
```mermaid
mindmap
  root((函数))
    定义
      映射关系
      定义域与值域
      函数三要素
    性质
      单调性
      奇偶性
      周期性
    常见函数
      一次函数
      二次函数
      指数函数
```
"""


class MermaidMindMapTool(BaseTool):
    """Generate mermaid mindmap diagrams for math knowledge points.

    Takes retrieved knowledge context and produces a mermaid mindmap
    that visualizes the knowledge point's structure: definitions,
    properties, formulas, methods, and relationships.
    """

    name = "mermaid_mindmap"
    is_sensitive = False

    def run(self, arguments: dict) -> ToolResult:
        knowledge_point = str(arguments.get("knowledge_point", "")).strip()
        context = str(arguments.get("context", "")).strip()

        if not knowledge_point:
            return ToolResult(
                tool_call_id=str(uuid4()),
                tool_name=self.name,
                success=False,
                status="failed",
                error=ToolError(code="INVALID_ARGUMENT", message="knowledge_point is required", retryable=False),
                metadata={"is_sensitive": self.is_sensitive},
            )

        llm = LlmService()
        if not llm.is_configured():
            return ToolResult(
                tool_call_id=str(uuid4()),
                tool_name=self.name,
                success=False,
                status="failed",
                error=ToolError(code="LLM_NOT_CONFIGURED", message="LLM API key or base URL not set", retryable=False),
                metadata={"is_sensitive": self.is_sensitive},
            )

        prompt = f"知识点：{knowledge_point}\n\n"
        if context:
            prompt += f"参考内容：\n{context}\n\n"
        prompt += "请生成该知识点的 mermaid mindmap 思维导图。"

        try:
            raw = llm.generate_text(prompt, system_prompt=MINDMAP_SYSTEM_PROMPT)
        except requests.RequestException as exc:
            return ToolResult(
                tool_call_id=str(uuid4()),
                tool_name=self.name,
                success=False,
                status="failed",
                error=ToolError(code="LLM_REQUEST_FAILED", message=str(exc), retryable=True),
                metadata={"is_sensitive": self.is_sensitive},
            )

        mermaid_code = self._extract_mermaid(raw)

        return ToolResult(
            tool_call_id=str(uuid4()),
            tool_name=self.name,
            success=True,
            status="executed",
            data={
                "knowledge_point": knowledge_point,
                "mermaid_code": mermaid_code,
                "raw_response": raw,
            },
            metadata={"is_sensitive": self.is_sensitive, "model_enabled": True},
        )

    def _extract_mermaid(self, text: str) -> str:
        """Extract mermaid code block from LLM response; fall back to full text."""
        import re

        match = re.search(r"```mermaid\s*\n(.*?)```", text, re.DOTALL)
        if match:
            code = match.group(1).strip()
        else:
            # Try without mermaid tag
            match = re.search(r"```\s*\n(mindmap\s.*?)```", text, re.DOTALL)
            if match:
                code = match.group(1).strip()
            else:
                code = text.strip()

        return self._sanitize_mermaid(code)

    def _sanitize_mermaid(self, code: str) -> str:
        """Fix common Mermaid syntax issues: quote unquoted nodes with special chars."""
        import re

        lines = code.split('\n')
        sanitized = []
        for line in lines:
            stripped = line.strip()
            if not stripped or stripped.startswith('mindmap') or stripped.startswith('root'):
                sanitized.append(line)
                continue

            # Count leading spaces for indentation
            indent = len(line) - len(line.lstrip())
            node_text = stripped

            # Skip already-quoted nodes and nodes without special chars
            if node_text.startswith('"') or node_text.startswith('('):
                sanitized.append(line)
                continue

            # If node contains special Mermaid chars, wrap in quotes
            if re.search(r"[()'<>=+\-*/{}[\]&|!]", node_text):
                # But don't double-wrap
                if not (node_text.startswith('"') and node_text.endswith('"')):
                    node_text = f'"{node_text}"'

            sanitized.append(' ' * indent + node_text)

        return '\n'.join(sanitized)
