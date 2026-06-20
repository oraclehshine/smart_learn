from app.guard.approval_service import ToolGuard
from app.logging.process_logger import ProcessLogger
from app.skills.base import BaseSkill
from app.tools.registry import get_tool


class MathKnowledgeWebSearchSkill(BaseSkill):
    """数学知识点 WebSearch Skill。

    目标：
    用户搜索某个数学知识点时，返回一份结构化 Markdown 文档。

    执行流程：
    1. 调用 web_search Tool 搜索知识点概念、定义和讲解；
    2. 调用 web_search Tool 搜索 Bilibili 相关讲解视频；
    3. 调用 web_search Tool 搜索相关题目和解析；
    4. 将搜索结果组装成 Markdown 草稿；
    5. 调用 generate_document Tool 对文档草稿进行生成或润色；
    6. 将本次 Skill 输入输出写入 business_process_logs。
    """

    name = "math_knowledge_websearch"

    def execute(self, context: dict) -> dict:
        knowledge_point = self._extract_knowledge_point(context)
        web_search = get_tool("web_search")
        generate_document = get_tool("generate_document")
        guard = ToolGuard()

        concept_result = guard.run_tool(
            web_search,
            {
                "query": f"{knowledge_point} 数学 概念 定义 讲解",
                "max_results": 5,
                "include_answer": True,
            },
        )
        video_result = guard.run_tool(
            web_search,
            {
                "query": f"site:bilibili.com {knowledge_point} 数学 知识点 讲解",
                "max_results": 5,
                "include_answer": False,
            },
        )
        exercise_result = guard.run_tool(
            web_search,
            {
                "query": f"{knowledge_point} 数学 例题 练习题 答案解析",
                "max_results": 5,
                "include_answer": True,
            },
        )

        markdown_draft = self._build_markdown(
            knowledge_point=knowledge_point,
            concept_data=concept_result.data or {},
            video_data=video_result.data or {},
            exercise_data=exercise_result.data or {},
        )

        document_result = guard.run_tool(
            generate_document,
            {
                "kind": "math_knowledge_markdown",
                "context": {
                    **context,
                    "query_text": markdown_draft,
                    "knowledge_point": knowledge_point,
                    "source": "web_search",
                },
            },
        )

        final_markdown = markdown_draft
        if document_result.success and document_result.data:
            final_markdown = document_result.data.get("content") or markdown_draft

        output = {
            "knowledge_point": knowledge_point,
            "markdown": final_markdown,
            "search_results": {
                "concept": concept_result.model_dump(),
                "video": video_result.model_dump(),
                "exercise": exercise_result.model_dump(),
            },
            "document_result": document_result.model_dump(),
        }

        self._log_process(context, output)
        return output

    def _extract_knowledge_point(self, context: dict) -> str:
        """从上下文提取知识点。

        第一阶段优先读取 context.knowledge_point；没有时退回用户原始 query_text。
        后续可以在意图识别阶段增加专门的 knowledge_point 抽取字段。
        """

        explicit = context.get("context", {}).get("knowledge_point")
        if explicit:
            return str(explicit).strip()
        return str(context.get("query_text", "")).strip() or "数学知识点"

    def _build_markdown(self, knowledge_point: str, concept_data: dict, video_data: dict, exercise_data: dict) -> str:
        """把搜索结果整理成结构化 Markdown。

        当前通过资料链接、视频链接、题目资料和配图建议实现“图文并茂”。
        后续如果增加图片搜索 Tool，可以把真实图片链接补到“配图建议”章节。
        """

        concept_items = self._format_results(concept_data.get("results", []))
        video_items = self._format_results(video_data.get("results", []))
        exercise_items = self._format_results(exercise_data.get("results", []))
        concept_answer = concept_data.get("answer") or "暂无自动摘要，请参考下方资料链接。"
        exercise_answer = exercise_data.get("answer") or "暂无自动摘要，请参考下方题目资料。"

        return f"""# {knowledge_point} 知识点学习文档

## 1. 简短标题

{knowledge_point}：概念理解、视频讲解与题目练习

## 2. 概念

{concept_answer}

## 3. 讲解

可以从以下角度理解这个知识点：

- 定义：先明确核心概念和适用条件；
- 图像或直观理解：尽量结合数轴、函数图像、几何图形或实际问题；
- 常见误区：关注易混概念、公式适用范围和计算步骤；
- 解题方法：总结典型题型中的固定思路。

参考资料：

{concept_items}

## 4. 视频推荐

以下是 Bilibili 等平台中与该知识点相关的讲解视频链接，建议优先选择标题清晰、讲解完整、例题较多的视频。

{video_items}

## 5. 题目

下面是和该知识点有关的题目资料与练习方向：

{exercise_answer}

题目资料：

{exercise_items}

## 6. 配图建议

- 如果是函数类知识点，建议配函数图像；
- 如果是几何类知识点，建议配几何示意图；
- 如果是概率统计类知识点，建议配表格、树状图或统计图；
- 后续可接入图片搜索 Tool 或本地题库图片资源，将图片上传 OSS 后在此处引用。
"""

    def _format_results(self, results: list[dict]) -> str:
        """将搜索结果格式化为 Markdown 列表。"""

        if not results:
            return "- 暂无搜索结果。"

        lines = []
        for index, item in enumerate(results, start=1):
            title = item.get("title") or "未命名资料"
            url = item.get("url") or ""
            content = item.get("content") or "暂无摘要。"
            if url:
                lines.append(f"{index}. [{title}]({url})\n   - 摘要：{content}")
            else:
                lines.append(f"{index}. {title}\n   - 摘要：{content}")
        return "\n".join(lines)

    def _log_process(self, context: dict, output: dict) -> None:
        """写入业务过程日志。

        如果本地开发环境暂时没有数据库连接，不阻断 Skill 主流程。
        """

        request_id = context.get("request_id")
        if not request_id:
            return

        try:
            ProcessLogger().log(
                {
                    "request_id": request_id,
                    "agent_run_id": context.get("agent_run_id"),
                    "stage": "math_knowledge_websearch",
                    "module_name": self.name,
                    "input_json": context,
                    "output_json": output,
                    "status": "completed",
                }
            )
        except Exception:
            return
