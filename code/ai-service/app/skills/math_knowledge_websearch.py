"""Math knowledge RAG skill — XML input + detailed prompt → 7-chapter document.

Orchestration flow:
1. RAG retrieve local knowledge from data/knowledge/
2. Web search supplement via Tavily (concept + video + exercise)
3. Mermaid mindmap generation via LLM
4. Assemble XML input with all collected materials
5. Single LLM call with detailed system prompt → complete 7-chapter document
"""

from app.guard.approval_service import ToolGuard
from app.logging.process_logger import ProcessLogger
from app.services.llm_service import LlmService
from app.skills.base import BaseSkill
from app.tools.registry import get_tool

DOCUMENT_SYSTEM_PROMPT = """\
你是资深的高中数学教研员，擅长将零散的知识来源整合为结构清晰、层次分明的学习文档。你的输出面向高中数学教师和自学的学生。

## 核心原则：先理解，再讲解

你拿到的 `<local_knowledge>` 是 RAG 检索到的原始知识点片段。这些内容往往以"笔记体"呈现——公式密集、推导简略、缺乏过渡说明。你的任务不是简单改写，而是：

1. **消化理解**：读懂每个公式的含义、每个推导的逻辑、每个例题的解题思想
2. **重新讲解**：用教师的语言，从定义出发，逐步展开，像上课一样把知识点讲透
3. **补充血肉**：为每个关键步骤加上"为什么这样做""这一步的依据是什么""常见错误是什么"
4. **串联知识**：指出不同方法之间的联系（如"比值代换和对均不等式本质上是同一思路的两种写法"）

## 输出规则（严格遵守）

- **直接从正文开始，不写任何前言、开场白、或说明你将要做什么。**
- **你的第一条输出必须是 `#` 标题，即第 1 章「概述」。**
- **不要在正文前输出类似"我将为你整理……""以下是……""好的，我来……"的文字。**
- **不要在正文后输出类似"以上就是……""希望这份资料对你有帮助"的结尾语。文档结束即停止。**

## 文档生成规则

### 一、整体结构
按以下固定章节顺序输出，不可省略或调换：
1. 概述
2. 知识框架（Mermaid 思维导图）
3. 本地知识库精讲
4. 网络资源 — 概念讲解
5. 网络资源 — 视频推荐
6. 网络资源 — 题目练习
7. 学习建议

### 二、各章节编写规范

**1. 概述**
- 用 2-3 句话说明本文档覆盖的知识范围、适用学段、整合了哪些来源。

**2. 知识框架（Mermaid 思维导图）**
- 必须输出一个 Mermaid mindmap 图。
- 根节点为知识点名称。
- 二级节点为该知识点的主要分类或子概念。
- 三级节点为每个子概念的关键公式、性质或方法。
- 若知识点之间有推导关系，用额外分支表达。
- 图放在 ```mermaid 代码块中。

**3. 本地知识库精讲 —— 最重要章节，务必详实**

这是你作为"数学老师"的主讲环节。你必须做到"理解后讲解"，而非"复制后排版"。

3.1 讲解结构：
- 每个子主题按「概念引入 → 定义/定理 → 公式推导 → 思路分析 → 关键注解」的顺序展开
- 概念引入：用一句话说明"我们要解决什么问题"
- 定义/定理：准确陈述，重要结论用 \\boxed{} 包裹
- 公式推导：逐步展开，每一步后面用括号注释依据（如"（由均值不等式）""（两边同时取对数）"）
- 思路分析：【必填】在例题解答前，用一段话说明解题的整体思路——"为什么选这个方法""突破口在哪里"
- 关键注解：标注易错点、适用范围、与其他方法的联系

3.2 例题要求：
- 必须包含至少 2 个完整例题，例题之间用 --- 分隔
- 每个例题必须给出至少 2 种不同的解法
- 每种解法前标注「解法一：xxx」「解法二：xxx」，说明该解法的核心思想
- 解答步骤中，关键推导行末用简短注释说明依据
- 例题后附「方法总结」：对比各解法的优缺点和适用场景

3.3 讲解深度要求：
- 不能只列公式不解释含义——每个公式出现后，至少用一句话说明它的几何意义或代数意义
- 不能直接跳到结论——推导过程要完整，省略的步骤用"（化简可得）""（整理得）"过渡
- 遇到学生容易混淆的概念（如左偏/右偏、绝对/条件不等式），用对比表格或"注意"标注区分
- 对于"构造"类方法（如构造函数、构造差函数），必须解释"为什么要这样构造""构造的灵感来源"

3.4 教学标注：
在讲解中适当插入以下类型的标注（至少各出现一次）：
- **注意**：易错点或使用条件限制
- **想一想**：引导学生主动思考的提问
- **技巧**：实用的解题技巧或记忆方法
- **联系**：指出当前内容与前面内容的关联

3.5 数学公式规范：
- 使用 LaTeX 语法
- 多行推导用 \\begin{aligned}...\\end{aligned} 或 \\begin{cases}...\\end{cases}
- 导数用 f'(x)，积分用 \\int，极限用 \\lim
- 分数用 \\frac{}{} 或行内 \\displaystyle\\frac{}{}

**4. 网络资源 — 概念讲解**
- 从网络搜索的"概念/定义"类结果中提取 2-4 条。
- 每条资源包含：标题（作超链接）、摘要（1-2 句）。
- 优先选择权威来源（教科书、百科、知名教育网站）。

**5. 网络资源 — 视频推荐**
- 从网络搜索的"视频"类结果中提取 3-5 条。
- 标题包含平台名（如 Bilibili）。
- 优先选择播放量高、讲解清晰的视频。

**6. 网络资源 — 题目练习**
- 从网络搜索中提取 3-5 个相关练习题或题型总结。
- 若搜索结果中有完整题目和解答，保留解答关键步骤。

**7. 学习建议**
- 用 4 条以内简洁的建议告诉学生如何高效使用本文档。
- 每条建议以 - 开头，应具体、可执行。

### 三、全局格式约束
- Markdown 方言：标准 CommonMark，兼容 GitHub Flavored Markdown。
- LaTeX 数学公式：块级公式用 $$...$$ 独占一行，行内公式用 $...$。
- 表格：必要时用表格整理对比性信息。
- 代码块：Mermaid 图使用 ```mermaid 标记。
- 引用：搜索结果中的原始引用保留超链接格式。
- 分隔线：在例题之间用 --- 分隔。

### 四、质量检查清单
生成文档前，确认：
- 7 个章节齐全且顺序正确
- Mermaid 图有效、节点关系正确
- **本地知识库精讲章节做到了"先理解后讲解"，而非简单复制粘贴**
- **每个例题都有思路分析 + 至少 2 种解法 + 方法总结**
- **关键步骤有注释说明依据，公式有含义解释**
- **至少出现了注意、想一想、技巧、联系各一次**
- 所有数学公式使用 LaTeX，可正确渲染
- 网络资源条目格式统一（编号 + 标题链接 + 摘要）
- 学习建议具体可执行
- 无 Hallucination——所有内容来自输入数据，不做虚构补充"""

XML_INPUT_TEMPLATE = """<local_knowledge>
{rag_context}
</local_knowledge>

<web_search_results>
{web_results}
</web_search_results>

<topic_info>
  <name>{knowledge_point}</name>
  <grade>高中</grade>
  <subject>数学</subject>
</topic_info>"""


class MathKnowledgeWebSearchSkill(BaseSkill):
    """数学知识点学习文档生成 Skill。

    融合：
    - 本地知识库 RAG（data/knowledge/ 中 20 个高中数学 .md 文件）
    - Tavily 网络搜索补充
    - Mermaid 思维导图
    - 结构化 7 章文档生成（通过详细 system prompt 驱动 LLM）
    """

    name = "math_knowledge_websearch"

    def execute(self, context: dict) -> dict:
        knowledge_point = self._extract_knowledge_point(context)
        knowledge_retrieval = get_tool("knowledge_retrieval")
        web_search = get_tool("web_search")
        mermaid_mindmap = get_tool("mermaid_mindmap")
        guard = ToolGuard()

        # ── Step 1: Local knowledge base RAG ──────────────────────────
        rag_result = guard.run_tool(
            knowledge_retrieval,
            {"query": knowledge_point, "top_k": 5, "max_chars": 4000, "mode": "context"},
        )
        rag_context = (rag_result.data or {}).get("context", "")
        rag_docs = (rag_result.data or {}).get("related_documents", [])

        # ── Step 2: Web search supplement ─────────────────────────────
        concept_result = guard.run_tool(
            web_search,
            {"query": f"{knowledge_point} 数学 概念 定义 公式", "max_results": 5, "include_answer": True},
        )
        video_result = guard.run_tool(
            web_search,
            {"query": f"site:bilibili.com {knowledge_point} 数学 讲解", "max_results": 5, "include_answer": False},
        )
        exercise_result = guard.run_tool(
            web_search,
            {"query": f"{knowledge_point} 数学 例题 练习题 解析", "max_results": 5, "include_answer": True},
        )

        # ── Step 3: Mermaid mind map ──────────────────────────────────
        mermaid_result = guard.run_tool(
            mermaid_mindmap,
            {"knowledge_point": knowledge_point, "context": rag_context},
        )
        mermaid_code = ""
        if mermaid_result.success and mermaid_result.data:
            mermaid_code = mermaid_result.data.get("mermaid_code", "")

        # ── Step 4: Assemble web results into structured text ─────────
        web_results_text = self._format_web_results(
            concept=concept_result.data or {},
            video=video_result.data or {},
            exercise=exercise_result.data or {},
        )

        # ── Step 5: Build XML input & call LLM ────────────────────────
        xml_input = XML_INPUT_TEMPLATE.format(
            rag_context=rag_context or "（本地知识库中暂无该知识点的直接匹配内容，请基于网络搜索结果生成文档。）",
            web_results=web_results_text,
            knowledge_point=knowledge_point,
        )

        final_markdown = self._generate_document(xml_input)

        # If LLM call failed, fall back to manual draft
        if not final_markdown:
            final_markdown = self._build_fallback_markdown(
                knowledge_point=knowledge_point,
                rag_context=rag_context,
                mermaid_code=mermaid_code,
                concept_data=concept_result.data or {},
                video_data=video_result.data or {},
                exercise_data=exercise_result.data or {},
            )

        output = {
            "knowledge_point": knowledge_point,
            "markdown": final_markdown,
            "mermaid_mindmap": mermaid_code,
            "sources": {
                "rag_documents": rag_docs,
                "web_concept": concept_result.model_dump(),
                "web_video": video_result.model_dump(),
                "web_exercise": exercise_result.model_dump(),
            },
            "rag_context_length": len(rag_context),
        }

        self._log_process(context, output)
        return output

    def _generate_document(self, xml_input: str) -> str:
        """Call LLM with the detailed system prompt + XML input. Retries on transient errors."""
        llm = LlmService()
        if not llm.is_configured():
            return ""
        for attempt in range(3):
            try:
                body = llm.chat(
                    messages=[
                        {"role": "system", "content": DOCUMENT_SYSTEM_PROMPT},
                        {"role": "user", "content": xml_input},
                    ],
                    temperature=0.3,
                )
                choices = body.get("choices") or []
                if choices:
                    content = choices[0].get("message", {}).get("content") or ""
                    if content:
                        return content
            except Exception:
                if attempt == 2:
                    import traceback
                    traceback.print_exc()
                continue
        return ""

    def _extract_knowledge_point(self, context: dict) -> str:
        explicit = context.get("context", {}).get("knowledge_point")
        if explicit:
            return str(explicit).strip()
        return str(context.get("query_text", "")).strip() or "数学知识点"

    def _format_web_results(self, concept: dict, video: dict, exercise: dict) -> str:
        """Format web search results as structured text for XML input."""
        parts = ["<concept_results>"]
        if concept.get("answer"):
            parts.append(f"概念摘要：{concept['answer']}")
        for item in concept.get("results", []):
            title = item.get("title", "未命名")
            url = item.get("url", "")
            content = item.get("content", "")
            parts.append(f"- [{title}]({url})：{content}")
        parts.append("</concept_results>")

        parts.append("<video_results>")
        for item in video.get("results", []):
            title = item.get("title", "未命名")
            url = item.get("url", "")
            content = item.get("content", "")
            parts.append(f"- [{title}]({url})：{content}")
        parts.append("</video_results>")

        parts.append("<exercise_results>")
        if exercise.get("answer"):
            parts.append(f"练习摘要：{exercise['answer']}")
        for item in exercise.get("results", []):
            title = item.get("title", "未命名")
            url = item.get("url", "")
            content = item.get("content", "")
            parts.append(f"- [{title}]({url})：{content}")
        parts.append("</exercise_results>")

        return "\n".join(parts)

    def _build_fallback_markdown(
        self, knowledge_point, rag_context, mermaid_code, concept_data, video_data, exercise_data
    ) -> str:
        """Minimal fallback when LLM is unavailable."""
        parts = [f"# {knowledge_point} 知识点学习文档\n"]
        if rag_context:
            parts.append(f"## 本地知识库\n\n{rag_context}\n")
        if mermaid_code:
            parts.append(f"## 思维导图\n\n```mermaid\n{mermaid_code}\n```\n")
        if concept_data.get("answer"):
            parts.append(f"## 概念讲解\n\n{concept_data['answer']}\n")
        return "\n".join(parts)

    def _log_process(self, context: dict, output: dict) -> None:
        request_id = context.get("request_id")
        if not request_id:
            return
        try:
            ProcessLogger().log({
                "request_id": request_id,
                "agent_run_id": context.get("agent_run_id"),
                "stage": "math_knowledge_rag",
                "module_name": self.name,
                "input_json": context,
                "output_json": output,
                "status": "completed",
            })
        except Exception:
            return
