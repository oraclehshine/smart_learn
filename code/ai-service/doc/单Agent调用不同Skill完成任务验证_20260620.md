# 单 Agent 调用不同 Skill 完成任务验证

## 1. 验证目的

本次验证选用 `math_agent`。目标不是让一个 Agent 亲自完成所有业务细节，而是确认它能根据数学任务类型选择不同 Skill，并保持统一的输入、日志和结果返回方式。

验证范围包含四类任务：

| 数学任务 | 目标 Skill | 当前状态 |
| --- | --- | --- |
| 知识点搜索与学习文档 | `math_knowledge_websearch` | 已接入 |
| 数学组卷 | `paper_generation` | 已接入，当前为基础版本 |
| 数学教案设计 | `lesson_plan_generation` | 已接入，当前为基础版本 |
| 数学题目讲解 | `math_problem_explanation` | 待新增 |

这份文档用于验证 Agent 调度方案。现有代码已经支持前三类调度；题目讲解需要补充独立 Skill 后再完成第四类验证。

## 2. 验证对象

Agent 文件：

```text
app/agents/math_agent.py
```

Agent 注册名：

```text
math_agent
```

MathAgent 接收意图识别结果，从 `context.intent.intent_type` 读取任务类型，再通过 Skill 注册表获取对应 Skill。

```python
intent_type = context.get("intent", {}).get("intent_type", "")

if intent_type == "math_lesson_plan_generation":
    skill_name = "lesson_plan_generation"
elif intent_type == "math_paper_generation":
    skill_name = "paper_generation"
else:
    skill_name = "math_knowledge_websearch"

return get_skill(skill_name).execute(context)
```

题目讲解 Skill 接入后，需要在这段调度中增加 `math_problem_explanation` 分支。

## 3. 调用链路

```mermaid
flowchart TD
    U[用户数学请求] --> API[FastAPI 查询接口]
    API --> E[提示词摘取]
    E --> I[小模型意图识别]
    I --> A[MathAgent]

    A -->|数学知识学习| S1[MathKnowledgeWebSearchSkill]
    A -->|数学组卷| S2[PaperGenerationSkill]
    A -->|数学教案| S3[LessonPlanGenerationSkill]
    A -.->|待新增| S4[MathProblemExplanationSkill]

    S1 --> G[ToolGuard]
    S2 --> G
    S3 --> G
    S4 -.-> G

    G --> T1[WebSearch Tool]
    G --> T2[GenerateDocument Tool]

    T1 --> R[统一结果]
    T2 --> R
    R --> DB[业务数据与日志落库]
```

Agent 只做任务选择。Skill 负责业务步骤，Tool 负责搜索、文档生成等具体动作；所有 Tool 调用继续经过 `ToolGuard`。

## 4. 统一输入上下文

当前三类任务与计划中的题目讲解任务使用同一套 Agent 上下文，减少 Skill 之间的接口差异。

```json
{
  "request_id": "req_local_math_001",
  "agent_run_id": "agent_run_local_001",
  "query_id": "query_local_001",
  "user_id": "user_local_001",
  "query_text": "讲解一元二次方程的求根公式",
  "intent": {
    "intent_type": "math_knowledge_learning",
    "confidence": 0.9,
    "route_advice": {
      "target_agent": "math_agent",
      "fallback_agent": "general_learning_agent"
    }
  },
  "context": {
    "subject": "math",
    "grade": "九年级",
    "knowledge_point": "一元二次方程"
  }
}
```

其中 `request_id`、`query_id` 和 `agent_run_id` 用于串联数据库记录与日志；`context` 可继续增加教材版本、难度和题量等业务参数。

## 5. 场景一：知识点搜索

### 5.1 测试输入

```text
搜索并讲解一元二次方程知识点，推荐 Bilibili 视频，并给出练习题。
```

### 5.2 预期路由

```text
intent_type: math_knowledge_learning
target_agent: math_agent
skill: math_knowledge_websearch
```

### 5.3 Skill 执行步骤

`MathKnowledgeWebSearchSkill` 分别搜索概念讲解、Bilibili 视频和相关练习题，然后组装 Markdown 草稿，最后调用 `generate_document` 生成或整理文档。

预期文档至少包含：

- 简短标题和知识点概念
- 知识点讲解
- 视频推荐及链接
- 题目与练习方向
- 配图建议

### 5.4 验收标准

搜索结果中的链接必须保留，视频结果应优先来自 Bilibili。Tool 执行失败时仍需返回标准 `ToolResult` 错误信息，不能直接抛出未经处理的网络异常。

## 6. 场景二：数学组卷

### 6.1 测试输入

```text
为九年级生成一份一元二次方程测试卷，包含 10 道选择题和 5 道解答题。
```

### 6.2 预期路由

```text
intent_type: math_paper_generation
target_agent: math_agent
skill: paper_generation
```

### 6.3 当前执行方式

`PaperGenerationSkill` 通过 `ToolGuard` 调用 `generate_document`，传入 `kind=paper` 和完整上下文。

当前版本能验证 MathAgent 到组卷 Skill、再到文档生成 Tool 的调用链。它还没有题库查询、难度分布、题型去重和答案校验能力，所以本轮只验调度和标准返回格式，不把试卷质量视为完成条件。

### 6.4 后续验收项

正式组卷应补充：

- 年级、教材版本和知识点范围
- 题型数量与分值
- 难度比例
- 题目、答案和解析的对应关系
- 题库来源与重复题检查

## 7. 场景三：数学教案设计

### 7.1 测试输入

```text
设计一份九年级一元二次方程教案，课时 45 分钟，包含导入、讲授、例题和课后作业。
```

### 7.2 预期路由

```text
intent_type: math_lesson_plan_generation
target_agent: math_agent
skill: lesson_plan_generation
```

### 7.3 当前执行方式

`LessonPlanGenerationSkill` 调用 `generate_document`，传入 `kind=lesson_plan`。未配置 LLM 时返回占位内容，配置完整时调用模型生成文档。

正式教案至少需要这些字段：教学目标、教学重难点、课时安排、教学步骤、例题、课堂练习和课后作业。若用户提供视频或文案资产，Skill 后续还应读取 OSS 索引，把资料摘要加入生成上下文。

## 8. 场景四：数学题目讲解

### 8.1 测试输入

```text
讲解题目：已知 x²-5x+6=0，求方程的两个根，并说明使用了什么方法。
```

### 8.2 目标路由

```text
intent_type: math_problem_explanation
target_agent: math_agent
skill: math_problem_explanation
```

### 8.3 待新增 Skill

建议新增文件：

```text
app/skills/math_problem_explanation.py
```

该 Skill 需要完成以下工作：

1. 提取题干、已知条件和求解目标。
2. 判断题型与涉及的知识点。
3. 生成分步解答，并检查计算结果。
4. 补充方法说明、易错点和同类练习题。

预期输出结构：

```json
{
  "problem": "已知 x²-5x+6=0，求方程的两个根",
  "knowledge_points": ["一元二次方程", "因式分解法"],
  "method": "因式分解法",
  "steps": [
    "将方程左边分解为 (x-2)(x-3)",
    "根据零乘积性质得到 x-2=0 或 x-3=0",
    "求得 x=2 或 x=3"
  ],
  "answer": "x₁=2，x₂=3",
  "common_mistakes": ["分解因式时符号错误"],
  "related_exercises": []
}
```

题目讲解不能只返回最终答案；分步过程、方法选择和易错点属于验收内容。

## 9. MathAgent 调度改造要求

题目讲解 Skill 完成后，MathAgent 调度建议调整为显式映射，避免分支继续增多：

```python
SKILL_BY_INTENT = {
    "math_knowledge_learning": "math_knowledge_websearch",
    "math_paper_generation": "paper_generation",
    "math_lesson_plan_generation": "lesson_plan_generation",
    "math_problem_explanation": "math_problem_explanation",
}
```

当意图不在映射中时，不应直接当作知识点搜索。更合适的处理方式是返回需要澄清的结果，或转给 `general_learning_agent`。

## 10. 日志验证

每次验证至少检查这些记录：

| 阶段 | 建议记录位置 | 检查内容 |
| --- | --- | --- |
| 提示词摘取 | `prompt_extractions` | 原始提示词、摘取结果、关键词 |
| 意图识别 | `intent_logs` | 意图类型、置信度、目标 Agent |
| Agent 执行 | `agent_runs` | `math_agent`、执行状态、输入输出 |
| Skill 调用 | `skill_calls` | Skill 名称、开始时间、结束状态 |
| Tool 调用 | `tool_calls` | Tool 参数、标准结果、耗时、错误 |
| 业务过程 | `business_process_logs` | 请求链路中的阶段输入输出 |
| 操作记录 | `operation_logs` | 执行主体、操作类型和结果 |

同一个请求的日志必须使用相同 `request_id`；Agent、Skill 和 Tool 记录还应关联 `agent_run_id`。

## 11. 单元测试方案

MathAgent 测试不应真实调用 Tavily 或 LLM，而应 mock `get_skill()`，验证不同意图选择了正确 Skill。

当前测试已覆盖知识学习路由和数学、非数学边界。完整验证还应补充以下用例，其中题目讲解用例要等 Skill 实现后启用：

```text
math_knowledge_learning       -> math_knowledge_websearch
math_paper_generation        -> paper_generation
math_lesson_plan_generation  -> lesson_plan_generation
math_problem_explanation     -> math_problem_explanation  # 待实现
```

执行命令：

```powershell
cd F:\smart_learn\smart_learn\code\ai-service
python -m pytest tests/test_math_agent.py tests/test_intent_router.py -q -p no:cacheprovider
```

## 12. 集成验证方案

单元测试通过后，再从 API 入口验证完整链路。启动服务：

```powershell
python -m uvicorn app.main:app --host 127.0.0.1 --port 8001 --reload
```

当前可在 `http://127.0.0.1:8001/docs` 中提交知识学习、数学组卷和数学教案请求，检查响应内容、数据库记录和日志关联。题目讲解应在 `math_problem_explanation` 完成后加入。WebSearch 集成测试需要在 `.env` 配置 Tavily Key；文档生成需要配置 LLM Key、模型名和 Base URL。

## 13. 验证结论条件

前三类任务已能验证“单 Agent 调用不同 Skill”的调度方式；四类任务全部完成时，应满足下列条件：

- 四类数学请求都进入 `math_agent`。
- MathAgent 按意图调用指定 Skill，没有调用错位。
- 非数学请求不会误进入 MathAgent。
- Skill 的 Tool 调用经过 `ToolGuard`。
- 返回结果符合统一数据格式，失败时带错误码和可重试标记。
- Agent、Skill、Tool 和业务过程日志能通过 `request_id` 串联。

当前结论：知识点搜索、数学组卷和数学教案已经具备调度基础；题目讲解仍需实现 `math_problem_explanation` Skill，完成后才能验证四类任务的完整闭环。
