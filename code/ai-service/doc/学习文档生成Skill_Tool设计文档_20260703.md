# 学习文档生成 Skill / Tool 设计文档

> 版本：1.0 | 日期：2026-07-03

## 1. 设计目标

新增 `learning_document_generation` Skill，根据用户画像和提示词自动生成一份「个性化学习文档」。文档覆盖知识点概念讲解、举例说明、图示解释和配套练习题，输出 Markdown + PDF 双格式，文风为幽默风趣的数学老师。

`MathAgent` 已有的 `intent_type == "math_knowledge_learning"` 分支负责路由到此 Skill。

### 1.1 核心需求

| 需求 | 说明 |
|------|------|
| 知识点讲解 | 调用 web_search 获取概念定义、公式、典型应用 |
| 举例学习 | 每个知识点至少 2-3 个难度递进的例题 |
| 图示解释 | 通过 mermaid-mcp-server 生成概念图/知识图谱 |
| 配套练习题 | 从本地 questions 表查 10 简单 + 4 中等 + 1 困难（每个知识点） |
| 题库不足降级 | 本地题目不够时用 web_search 搜索公开题目补足 |
| 双格式输出 | Markdown（编辑/预览） + PDF（打印/分发） |
| 幽默文风 | LLM 以幽默数学老师人设撰写，穿插表情包和趣味比喻 |

### 1.2 非功能约束

- web_search 搜索结果不直接原文照搬，需 LLM 整合改写
- MCP Tool 不可用时自动降级（mermaid 图 → 文字描述，pandoc → 仅 Markdown）
- 文档保存为 content_assets 记录（asset_type = `learning_document`），正文存 MinIO

---

## 2. 调用链

### 2.1 全链路总览

```mermaid
flowchart TD
    U[用户] -->|"帮我学习函数的单调性"| FE[前端]
    FE --> QS[QueryService]
    QS --> DB1[(student_profiles)]
    DB1 --> QS
    QS --> IM[IntentModel<br/>小模型意图识别]
    IM -->|intent_type: math_knowledge_learning| MA[MathAgent]
    MA --> SR[SkillRegistry]
    SR --> SK[LearningDocumentGenerationSkill]
    
    SK --> T1[Tool 1<br/>parse_learning_requirements]
    T1 --> LLM1[LLM]
    
    SK --> T2[Tool 2<br/>web_search × N]
    T2 --> Tavily[Tavily API]
    
    SK --> T3[Tool 3<br/>query_question_bank]
    T3 --> DB2[(questions)]
    
    SK --> T4[Tool 4<br/>generate_learning_document]
    T4 --> LLM2[LLM]
    
    SK --> T5[Tool 5<br/>mcp.mermaid.render]
    T5 --> Mermaid[Mermaid MCP]
    
    SK --> T6[Tool 6<br/>mcp.pandoc.convert]
    T6 --> Pandoc[Pandoc MCP]
    
    SK --> T7[Tool 7<br/>save_learning_document]
    T7 --> MinIO[(MinIO)]
    T7 --> DB3[(content_assets)]
    
    SK --> QS
    QS --> FE
    FE --> U
```

### 2.2 路由分支

```
intent_type == "math_knowledge_learning"
  → get_skill("learning_document_generation").execute(context)

context 中包含:
  - user_id, user_profile_id, user_info (年级/强弱项)
  - query_text (用户自然语言输入)
  - knowledge_points (意图识别出的知识点列表)
```

### 2.3 降级策略

```mermaid
flowchart LR
    subgraph Happy["正常路径"]
        A1[web_search 搜索] --> B1[LLM 整合改写]
        B1 --> C1[mermaid 生成概念图]
        C1 --> D1[pandoc MD→PDF]
    end
    
    subgraph Fallback["降级路径"]
        A2[web_search 不可用]
        B2[LLM 模型不可用]
        C2[mermaid MCP 不可用]
        D2[pandoc MCP 不可用]
    end
    
    A2 -->|"返回空 + 标记"| A3[LLM 凭知识生成概念]
    B2 -->|"回退规则模板"| B3[使用搜索原文片段]
    C2 -->|"替换为"| C3["📊 文字描述代替图表"]
    D2 -->|"仅保留"| D3[Markdown 格式输出]
```

---

## 3. 数据流转

### 3.1 全链路时序

```mermaid
sequenceDiagram
    actor User
    participant QS as QueryService
    participant MA as MathAgent
    participant SK as LearningDocument<br/>GenerationSkill
    participant LLM as LLM Service
    participant Web as Tavily Web Search
    participant DB as PostgreSQL
    participant MCP1 as Mermaid MCP
    participant MCP2 as Pandoc MCP
    participant OSS as MinIO
    
    User->>QS: "帮我学习函数的单调性"
    QS->>DB: SELECT FROM student_profiles WHERE user_id=...
    DB-->>QS: {grade, weaknesses, strengths, recent_kps}
    
    Note over QS: 组装 context<br/>user_info + query_text
    
    QS->>MA: context
    MA->>SK: execute(context)
    
    Note over SK: Step 1 — 需求解析
    SK->>LLM: parse_learning_requirements(query_text, user_info)
    LLM-->>SK: {knowledge_points:["kp_func_003"],<br/>user_name:"小明", style:"humorous"}
    
    Note over SK: Step 2 — 知识点搜索（并行）
    par 概念搜索
        SK->>Web: search("函数单调性 定义 概念")
        Web-->>SK: concept_results
    par 例题搜索
        SK->>Web: search("函数单调性 典型例题 讲解")
        Web-->>SK: example_results
    par 趣味搜索
        SK->>Web: search("函数单调性 生活应用 趣味")
        Web-->>SK: fun_results
    end
    
    Note over SK: Step 3 — 题库检索
    SK->>DB: SELECT FROM questions<br/>WHERE knowledge_point_id = 'kp_func_003'<br/>AND difficulty = 'basic' LIMIT 10
    DB-->>SK: easy_questions
    SK->>DB: SELECT ... WHERE difficulty = 'medium' LIMIT 4
    DB-->>SK: medium_questions
    SK->>DB: SELECT ... WHERE difficulty = 'hard' LIMIT 1
    DB-->>SK: hard_questions
    
    Note over SK: Step 4 — 生成文档
    SK->>LLM: generate_learning_document<br/>(concepts + examples + questions + style)
    LLM-->>SK: markdown_document
    
    Note over SK: Step 5 — 图表生成
    SK->>MCP1: render_mermaid(concept_map)
    MCP1-->>SK: diagram_png
    
    Note over SK: Step 6 — PDF 转换
    SK->>MCP2: convert_md_to_pdf(markdown)
    MCP2-->>SK: pdf_bytes
    
    Note over SK: Step 7 — 保存
    SK->>OSS: upload MD + PDF + PNG
    OSS-->>SK: object_keys
    SK->>DB: INSERT INTO content_assets<br/>(asset_type='learning_document', ...)
    DB-->>SK: asset_id
    
    SK-->>MA: {doc_id, title, preview_markdown, oss_keys}
    MA-->>QS: AnswerResponse
    QS-->>User: 预览文档 + 下载链接
```

---

## 4. Skill 层设计

### 4.1 Skill 总览

| Skill | 意图 | 说明 |
|-------|------|------|
| `learning_document_generation` | `math_knowledge_learning` | 知识点学习：搜索→题库→文档→图表→PDF→保存 |

### 4.2 LearningDocumentGenerationSkill 编排逻辑

```python
class LearningDocumentGenerationSkill(BaseSkill):
    name = "learning_document_generation"

    def execute(self, context: dict) -> dict:
        guard = ToolGuard()
        user_info = context.get("user_info", {})
        user_name = user_info.get("nickname", "同学")

        # ── Step 1: 需求解析 ──
        req = guard.run_tool(
            get_tool("parse_learning_requirements"),
            {"query_text": context["query_text"],
             "user_info": user_info}
        )
        knowledge_points = req.data["knowledge_points"]
        style = req.data.get("style", "humorous_math_teacher")

        # ── Step 2: 并行 Web 搜索 ──
        search_results = {}
        for kp in knowledge_points:
            concept_task = guard.run_tool(
                get_tool("web_search"),
                {"query": f"{kp['name']} 数学 概念 定义 性质", "max_results": 5}
            )
            example_task = guard.run_tool(
                get_tool("web_search"),
                {"query": f"{kp['name']} 典型例题 讲解 高中数学", "max_results": 5}
            )
            fun_task = guard.run_tool(
                get_tool("web_search"),
                {"query": f"{kp['name']} 生活应用 趣味数学 梗", "max_results": 3}
            )
            search_results[kp["id"]] = {
                "concept": concept_task.data if concept_task.success else [],
                "examples": example_task.data if example_task.success else [],
                "fun_facts": fun_task.data if fun_task.success else [],
            }

        # ── Step 3: 本地题库检索 ──
        questions = {}
        for kp in knowledge_points:
            for diff, limit in [("basic", 10), ("medium", 4), ("hard", 1)]:
                result = guard.run_tool(
                    get_tool("query_question_bank"),
                    {"knowledge_point_id": kp["id"],
                     "difficulty": diff,
                     "limit": limit}
                )
                questions.setdefault(kp["id"], {})[diff] = result.data["questions"]

        # ── Step 4: LLM 生成文档 ──
        doc = guard.run_tool(
            get_tool("generate_learning_document"),
            {"user_name": user_name,
             "knowledge_points": knowledge_points,
             "search_results": search_results,
             "questions": questions,
             "style": style}
        )
        markdown = doc.data["markdown"]
        title = doc.data["title"]

        # ── Step 5: 图表生成 (mermaid MCP, 可降级) ──
        try:
            diagram = guard.run_tool(
                get_tool("mcp.mermaid.render"),
                {"diagram_code": doc.data.get("mermaid_code", ""),
                 "output_format": "png"}
            )
        except Exception:
            diagram = None  # 降级：文档中保留文字描述

        # ── Step 6: PDF 转换 (pandoc MCP, 可降级) ──
        try:
            pdf = guard.run_tool(
                get_tool("mcp.pandoc.convert"),
                {"input": markdown,
                 "from_format": "markdown",
                 "to_format": "pdf",
                 "pdf_engine": "tectonic"}
            )
        except Exception:
            pdf = None  # 降级：仅输出 Markdown

        # ── Step 7: 保存 ──
        saved = guard.run_tool(
            get_tool("save_learning_document"),
            {"title": title,
             "markdown": markdown,
             "pdf_bytes": pdf.data if pdf else None,
             "diagram_png": diagram.data if diagram else None,
             "user_id": context["user_id"],
             "user_profile_id": context.get("user_profile_id"),
             "knowledge_point_ids": [kp["id"] for kp in knowledge_points]}
        )

        return {
            "doc_id": saved.data["doc_id"],
            "title": title,
            "status": "saved",
            "preview_markdown": markdown[:500],
            "oss_keys": saved.data["oss_keys"],
            "has_pdf": pdf is not None,
            "has_diagram": diagram is not None,
        }
```

---

## 5. Tool 层设计

### 5.1 Tool 总览

| # | Tool 名称 | 类型 | is_sensitive | 说明 |
|---|----------|------|-------------|------|
| 1 | `parse_learning_requirements` | LLM 调用 | false | 从自然语言 + 用户画像提取学习需求 |
| 2 | `web_search` | 外部 API | false | **已有** — Tavily 搜索引擎，无需改造 |
| 3 | `query_question_bank` | DB 查询 | false | **与组卷 Skill 共用** — 查 questions 表 |
| 4 | `generate_learning_document` | LLM 调用 | false | 整合搜索结果 + 题目 → Markdown 文档 |
| 5 | `mcp.mermaid.render` | 外部 MCP | false | Mermaid 图表 → PNG |
| 6 | `mcp.pandoc.convert` | 外部 MCP | false | Markdown → PDF |
| 7 | `save_learning_document` | DB + MinIO | **true** | 文档入库 + 上传 |

### 5.2 parse_learning_requirements（新增）

**职责**：调用 LLM 从用户自然语言中提取学习需求的元信息。

```python
class ParseLearningRequirementsTool(BaseTool):
    name = "parse_learning_requirements"
    is_sensitive = False

    def run(self, arguments: dict) -> ToolResult:
        query_text = arguments["query_text"]
        user_info = arguments.get("user_info", {})

        system_prompt = """你是智能教学平台的学情分析助手。
根据用户输入和用户画像，提取学习需求元信息。输出严格 JSON：

{
  "knowledge_points": [
    {"id": "kp_xxx", "name": "知识点中文名"}
  ],
  "style": "humorous_math_teacher",
  "focus": "理解定义|刷题练习|考前复习|趣味入门"
}

已知用户信息：
- 年级：{grade}
- 薄弱知识点：{weaknesses}
- 强项：{strengths}
"""
        # 如果 query_text 中的知识点在本地 knowledge_points 表中找不到，
        # 返回 name 并在后续 Skill 层做 fuzzy match 或新建知识点记录。
```

### 5.3 generate_learning_document（新增）

**职责**：核心 LLM 调用，将所有素材整合为一份完整的学习文档。

LLM System Prompt 核心指令：

```
你是"老K老师"——一位幽默风趣的高中数学老师，擅长用表情包、
网络梗和生活比喻讲解数学知识。你的课堂金句频出，学生爱听。

任务：根据以下素材生成一份 Markdown 学习文档。

要求：
1. 标题格式："{user_name}学习{知识点名称}的学习文档"
2. 包含以下章节：
   ## 一、概念小课堂 📚
      - 用通俗语言解释定义，配一个形象比喻
   ## 二、核心要点 ⚡
      - 关键公式/性质，用 LaTeX 书写
   ## 三、举个栗子 🌰
      - 2-3 个难度递进的例题，逐步讲解
   ## 四、一图胜千言 🎨
      - 插入 Mermaid 概念图代码块
   ## 五、练练手 💪
      - 基础题、进阶题、挑战题
   ## 六、老K的课后总结 📝
      - 1-2 句金句总结 + 鼓励
3. 文风：幽默、口语化，适当插入表情包描述如"(此处应有熊猫头震惊.jpg)"
4. 数学公式全部用 $LaTeX$ 格式
5. 例题和练习题都要有详细解析（解析折叠在 `<details>` 标签中）

素材：
- Web 搜索结果：{search_results}
- 配套题目：{questions}
```

### 5.4 query_question_bank（与组卷 Skill 共用）

**说明**：此 Tool 与 [数学试卷生成Skill_Tool设计文档](数学试卷生成Skill_Tool设计文档.md) 中设计的 `query_question_bank` 完全相同，不做重复设计。

```sql
-- 学习文档场景的查询模式：
SELECT * FROM questions
WHERE knowledge_point_id = $1
  AND difficulty = $2          -- basic / medium / hard
ORDER BY usage_count ASC, last_used_at ASC
LIMIT $3;                      -- 10 / 4 / 1
```

**题库不足时的降级**：

| 场景 | 策略 |
|------|------|
| 题目数量不足 (e.g. 只需要 10 道 basic 但库中只有 6 道) | 返回已有的 6 道，标记 `insufficient: true, found: 6, requested: 10` |
| 完全无匹配题目 | 返回空列表，Skill 层调用 web_search 搜索公开题，或调 LLM 生成 |
| LLM 生成补充题 | source 标记为 `llm_generated`，不写入 questions 表（仅在文档中展示） |

### 5.5 mcp.mermaid.render（外部 MCP）

**职责**：将 Mermaid 代码块渲染为 PNG 图片，嵌入文档和 PDF。

```yaml
# config/mcp_servers.local.yaml 新增
- name: mermaid
  type: stdio
  command: npx.cmd
  args: ["-y", "@peng-shawn/mermaid-mcp-server"]
  timeout_seconds: 30
  allowed_tools:
    - render_diagram
  risk_level: low
```

**Skill 层调用方式**：

```python
# Tool 名称遵循 MCP 命名规则
mermaid_tool = get_tool("mcp.mermaid.render_diagram")
result = guard.run_tool(mermaid_tool, {
    "diagram_code": """
        graph TD
            A[函数单调性] --> B[单调递增]
            A --> C[单调递减]
            B --> D["f'(x) > 0"]
            C --> E["f'(x) < 0"]
    """,
    "output_format": "png"
})
```

### 5.6 mcp.pandoc.convert（外部 MCP）

**职责**：将生成的 Markdown 转换为高质量 PDF，支持数学公式渲染。

```yaml
# config/mcp_servers.local.yaml 新增
- name: pandoc
  type: stdio
  command: npx.cmd
  args: ["-y", "@vivekVells/mcp-pandoc"]
  timeout_seconds: 60
  allowed_tools:
    - convert
  risk_level: low
```

**Skill 层调用方式**：

```python
pandoc_tool = get_tool("mcp.pandoc.convert")
result = guard.run_tool(pandoc_tool, {
    "input": markdown_content,
    "from_format": "markdown",
    "to_format": "pdf",
    "pdf_engine": "tectonic",    # 或 xelatex
    "highlight_style": "tango",
    "css": "body { font-family: 'Noto Sans CJK SC'; }"
})
```

> **注意**：PDF 生成依赖中文字体。开发环境需确保容器中有 `noto-fonts-cjk` 或等效字体包。

### 5.7 save_learning_document（新增）

**职责**：用户确认后将文档（MD + PDF + 配图）上传 MinIO，写 content_assets 索引。

```python
class SaveLearningDocumentTool(BaseTool):
    name = "save_learning_document"
    is_sensitive = True  # 写入 MinIO + DB，需 ToolGuard 授权

    def run(self, arguments: dict) -> ToolResult:
        doc_id = f"doc_{uuid4().hex[:12]}"
        title = arguments["title"]
        markdown = arguments["markdown"]
        bucket = "smartlearn"

        # 1. 上传 Markdown
        oss_key_md = oss_service.upload(
            bucket, f"learning_documents/{doc_id}/document.md", markdown
        )

        # 2. 上传 PDF（可选）
        oss_key_pdf = None
        if arguments.get("pdf_bytes"):
            oss_key_pdf = oss_service.upload(
                bucket, f"learning_documents/{doc_id}/document.pdf",
                arguments["pdf_bytes"]
            )

        # 3. 上传配图（可选）
        oss_key_diagram = None
        if arguments.get("diagram_png"):
            oss_key_diagram = oss_service.upload(
                bucket, f"learning_documents/{doc_id}/diagram.png",
                arguments["diagram_png"]
            )

        # 4. 写 content_assets 索引
        content_asset_repo.create({
            "asset_type": "learning_document",
            "biz_type": "learning_document",
            "title": title,
            "bucket_name": bucket,
            "object_key": oss_key_md,
            "knowledge_point_ids": arguments.get("knowledge_point_ids", []),
            "metadata": {
                "oss_key_pdf": oss_key_pdf,
                "oss_key_diagram": oss_key_diagram,
                "user_id": arguments.get("user_id"),
                "user_profile_id": arguments.get("user_profile_id"),
            },
            "created_by": arguments.get("user_id"),
        })

        return ToolResult(success=True, status="executed", data={
            "doc_id": doc_id,
            "oss_keys": {
                "markdown": oss_key_md,
                "pdf": oss_key_pdf,
                "diagram": oss_key_diagram,
            }
        })
```

---

## 6. 关键数据结构

### 6.1 context 结构（MathAgent 传入 Skill）

```json
{
    "request_id": "req_abc123",
    "query_id": "q_456",
    "user_id": "u_001",
    "user_profile_id": "prof_001",
    "user_info": {
        "nickname": "小明",
        "grade": "高一",
        "subject_weaknesses": ["kp_func_003"],
        "subject_strengths": ["kp_func_001", "kp_func_002"],
        "recent_knowledge_points": ["kp_func_003"],
        "learning_style": "visual"
    },
    "query_text": "帮我学习函数的单调性，我老是搞混递增和递减",
    "intent": {
        "intent_type": "math_knowledge_learning",
        "confidence": 0.92,
        "knowledge_points": [{"id": "kp_func_003", "name": "函数的单调性"}]
    }
}
```

### 6.2 Skill 返回 — 预览态

```json
{
    "doc_id": "doc_a1b2c3d4e5f6",
    "title": "小明学习函数单调性的学习文档",
    "status": "preview",
    "preview_markdown": "# 小明学习函数单调性的学习文档\n\n> 🎉 嘿！小明同学，我是老K老师...",
    "sections": [
        {"title": "一、概念小课堂 📚", "type": "concept"},
        {"title": "二、核心要点 ⚡", "type": "key_points"},
        {"title": "三、举个栗子 🌰", "type": "examples"},
        {"title": "四、一图胜千言 🎨", "type": "diagram"},
        {"title": "五、练练手 💪", "type": "exercises", "question_count": 15},
        {"title": "六、老K的课后总结 📝", "type": "summary"}
    ],
    "has_pdf": true,
    "has_diagram": true,
    "knowledge_points": ["函数的单调性"],
    "question_stats": {
        "from_bank": {"basic": 8, "medium": 4, "hard": 1},
        "llm_generated": {"basic": 2, "medium": 0, "hard": 0}
    }
}
```

### 6.3 生成的 Markdown 文档示例

```markdown
# 小明学习函数单调性的学习文档

> 🎉 嘿！小明同学，我是你的数学向导老K老师！
> 听说你对函数单调性有点懵？别慌，今天老K带你彻底搞定它！
> (此处应有柴犬doge自信微笑.jpg)

---

## 一、概念小课堂 📚

### 1.1 什么是函数的单调性？

想象你在爬山 🏔️——

- **单调递增** = 你一直在往上爬，每一步都比前一步高
- **单调递减** = 你一直在往下走，每一步都比前一步低

数学上这么说：

> 对于函数 $f(x)$，在区间 $I$ 上：
> - 若 $x_1 < x_2$ 时恒有 $f(x_1) < f(x_2)$，则 $f(x)$ 在 $I$ 上**单调递增** 📈
> - 若 $x_1 < x_2$ 时恒有 $f(x_1) > f(x_2)$，则 $f(x)$ 在 $I$ 上**单调递减** 📉

老K口诀：**"x 大 y 大是递增，x 大 y 小是递减"**——就这一句话，够了！

---

## 二、核心要点 ⚡

| 判断方法 | 做法 | 口诀 |
|---------|------|------|
| 定义法 | 设 $x_1 < x_2$，比较 $f(x_1)$ 和 $f(x_2)$ | "作差看符号" |
| 导数法 | $f'(x) > 0$ → 递增，$f'(x) < 0$ → 递减 | "导正增，导负减" |
| 图像法 | 从左往右看，图像上升→递增，下降→递减 | "左低右高升，左高右低落" |

---

## 三、举个栗子 🌰

### 例题 1（入门级）
判断函数 $f(x) = x^2$ 在 $[0, +\infty)$ 上的单调性。

**老K带路**：设 $0 \le x_1 < x_2$，则
$$f(x_2) - f(x_1) = x_2^2 - x_1^2 = (x_2 - x_1)(x_2 + x_1)$$

因为 $x_2 - x_1 > 0$ 且 $x_2 + x_1 > 0$，所以 $f(x_2) - f(x_1) > 0$，即 $f(x_2) > f(x_1)$。

✅ $f(x) = x^2$ 在 $[0, +\infty)$ 上**单调递增**！

<details><summary>点击展开详细解析</summary>
关键步骤：作差 → 因式分解 → 判断符号。很多同学卡在"符号判断"这一步，
其实只要确定各项的正负就好啦~(此处应有猫猫摸头.gif)
</details>

---

## 四、一图胜千言 🎨

\`\`\`mermaid
graph TD
    A[函数单调性] --> B[判断方法]
    A --> C[常见函数]
    B --> D[定义法: x1<x2 比较 fx1 fx2]
    B --> E[导数法: 求导看正负]
    B --> F[图像法: 看走势]
    C --> G[二次函数: 对称轴二分]
    C --> H[指数函数: 底数决定]
    C --> I[对数函数: 定义域内单调]
\`\`\`

---

## 五、练练手 💪

### 🌱 基础题 (10道)

**题1** 判断函数 $f(x) = 2x + 1$ 在 $\mathbb{R}$ 上的单调性。
<details><summary>查看答案</summary>
单调递增。$f'(x) = 2 > 0$
</details>

... (更多题目)

### 🔥 进阶题 (4道)

...

### 💀 挑战题 (1道)

**题15** 已知 $f(x)$ 在 $\mathbb{R}$ 上可导，且 $f'(x) + f(x) > 0$，
证明：函数 $g(x) = e^x f(x)$ 在 $\mathbb{R}$ 上单调递增。

<details><summary>查看答案</summary>
对 $g(x)$ 求导：$g'(x) = e^x f(x) + e^x f'(x) = e^x[f(x) + f'(x)]$
由条件知 $f'(x) + f(x) > 0$，且 $e^x > 0$，故 $g'(x) > 0$
∴ $g(x)$ 在 $\mathbb{R}$ 上单调递增。✅
</details>

---

## 六、老K的课后总结 📝

> "单调性就是函数的'人生轨迹'——一直在往上走，那就是递增型人格；
> 一路往下滑，那就是递减型选手。你是哪一种？😏
>
> 记住：**导数为正就往上冲，导数为负就往下跌**。做题时先求导，再看正负，
> 90% 的单调性题目就搞定了！
>
> 小明加油！下次见~ 👋
```

---

## 7. ToolGuard 安全设计

| Tool | 敏感原因 | 授权方式 |
|------|---------|---------|
| `save_learning_document` | 写 MinIO + DB | 用户确认后执行 |
| `web_search` | 只读外部 API | 无需授权 |
| `query_question_bank` | 只读本地 DB | 无需授权 |
| `generate_learning_document` | LLM 调用（无副作用） | 无需授权 |
| `mcp.mermaid.render` | 外部 MCP 只读 | 无需授权 |
| `mcp.pandoc.convert` | 外部 MCP 只读 | 无需授权 |

---

## 8. 需要新增的表

**无需新建表**。复用 `content_assets` 即可：

| content_assets 字段 | 学习文档场景的填充值 |
|---------------------|-------------------|
| `asset_type` | `learning_document` |
| `biz_type` | `learning_document` |
| `title` | 文档标题，如"小明学习函数单调性的学习文档" |
| `bucket_name` | `smartlearn` |
| `object_key` | `learning_documents/{doc_id}/document.md` |
| `knowledge_point_ids` | 关联的知识点 UUID 数组 |
| `metadata` | `{oss_key_pdf, oss_key_diagram, user_id, user_profile_id}` |
| `text_excerpt` | Markdown 前 200 字摘录 |

---

## 9. 实施计划

| 阶段 | 内容 | 涉及文件 |
|------|------|---------|
| Phase 1 | 接入 mermaid + pandoc MCP Server | `config/mcp_servers.local.yaml` |
| Phase 2 | 实现 3 个新 Tool | `app/tools/learning_tools.py` |
| Phase 3 | 实现 `LearningDocumentGenerationSkill` | `app/skills/learning_document_generation.py` |
| Phase 4 | 扩展 `MathAgent` 路由 | `app/agents/math_agent.py` |
| Phase 5 | 扩展 `SkillRegistry` + `ToolRegistry` | `app/skills/registry.py`, `app/tools/registry.py` |
| Phase 6 | `query_question_bank` Tool 实现（组卷+学习文档共用） | `app/tools/paper_tools.py` |
| Phase 7 | 集成测试 | `tests/test_learning_document_skill.py` |

---

## 10. 与组卷 Skill 的共用部分

| 组件 | 共用方式 |
|------|---------|
| `query_question_bank` Tool | 同一份实现，不同 Skill 各自调用 |
| `content_assets` 表 | asset_type 区分：`paper` vs `learning_document` |
| MinIO bucket | 同一个 `smartlearn`，路径不同：`papers/` vs `learning_documents/` |
| `student_profiles` | 同一个 user_info 注入逻辑 |
| `web_search` | 完全共用 |

---

*文档版本：v1.0 | 2026年7月*
