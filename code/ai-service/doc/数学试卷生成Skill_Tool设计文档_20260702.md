# 数学试卷生成 Skill / Tool 设计文档

> 版本：3.0 | 日期：2026-07-02 | 基于当前代码基线（app/skills/、app/tools/）

## 1. 设计目标

将当前骨架级的 `PaperGenerationSkill`（仅透传 `generate_document` 占位 Tool）升级为完整的数学试卷生成链路，支持按题型、难度、题量、分值生成结构化试卷，并提供参考答案与知识点映射。

`MathAgent` 已有的 `intent_type == "math_paper_generation"` 分支（见 [app/agents/math_agent.py](../app/agents/math_agent.py)）直接调度 `paper_generation` Skill，无需额外 Agent。本设计只关注 Skill 编排与 Tool 拆解。

### 1.1 核心需求

| 需求 | 说明 |
| --- | --- |
| 多题型支持 | 选择题、填空题、解答题、证明题，每种题型独立配置题量与分值 |
| 难度分层 | 基础 / 中等 / 困难 三级，支持按比例或绝对数量分配 |
| 知识点覆盖 | 试卷中每道题绑定 knowledge_point_id，输出知识点分布统计 |
| 答案解析 | 每道题附带详细解析（解题步骤、关键公式、常见误区） |
| 自动组卷 | 从题库中按约束条件筛选题目，未命中时调用 LLM 生成新题 |
| 缺参反问 | 需求中缺少难度、题量、知识点等关键参数时，生成澄清问题向用户提问 |
| 用户确认保存 | 试卷生成后先预览，用户接受后才持久化到 OSS 和数据库 |
| 特殊考试模板 | 中考、高考等有固定题型的标准化考试，使用独立 Skill + 固定模板生成 |
| 输出格式 | JSON 结构化试卷 + Markdown 可打印版本 |

### 1.2 非功能约束

- Tool 层只做原子操作，不包含业务编排逻辑
- Skill 层通过 ToolGuard 调用所有 Tool，敏感 Tool 自动进入授权流程
- LLM 生成题目时附带 `source: "llm_generated"` 标记，与题库抽题区分
- 试卷保存仅在用户确认后执行，不自动入库
- 长耗时组卷任务通过 Kafka 异步执行，同步接口返回 task_id

---

## 2. 用户上下文传递

从 `QueryService` 出发，经 `MathAgent` 到 `PaperGenerationSkill` 的 `context` 中必须携带以下用户信息，供需求解析和试卷个性化使用。

### 2.1 context 扩展字段

```
{
    "request_id": "req_...",
    "query_id": "...",
    "user_id": "u_001",                          // 用户唯一标识
    "user_profile_id": "prof_001",               // 用户画像编号（关联学习记录、薄弱知识点）
    "user_info": {                                // 用户画像摘要
        "grade": "高一",
        "subject_strengths": ["函数", "几何"],
        "subject_weaknesses": ["概率统计"],
        "recent_knowledge_points": ["kp_func_001", "kp_func_002"],
        "learning_style": "visual"                // 可选，后续用于题目呈现偏好
    },
    "query_text": "生成一份高一函数单元测试卷",
    "intent": {...},
    "context": {...}
}
```

### 2.2 来源与注入点

| 字段 | 来源 | 注入位置 |
| --- | --- | --- |
| `user_id` | `QueryRequest.user_id` | `QueryService.handle_query()` 透传 |
| `user_profile_id` | 后端根据 `user_id` 查询 `student_profiles` 表 | `QueryService` 扩展查询 |
| `user_info` | 后端查询结果摘要 | `QueryService` 扩展查询 |

`QueryService` 当前只透传 `req.user_id`。需要扩展：在组装 `context` 前查询用户画像，将 `user_profile_id` 和 `user_info` 加入 `context`，再传给 `agent.run(context)`。

---

## 3. 调用链

### 3.1 通用试卷生成（含缺参反问）

```text
POST /api/ai/query  { query_text: "帮我生成一份试卷" }
  -> QueryService 组装 context（含 user_id, user_profile_id, user_info）
  -> PromptExtractor.extract()
  -> SmallModelIntentClient.recognize()
     intent_type = "math_paper_generation"      // 通用组卷
     target_agent = "math_agent"
  -> MathAgent.run()
     intent_type == "math_paper_generation"
     -> get_skill("paper_generation").execute(context)
        -> PaperGenerationSkill.execute()
           1. ToolGuard.run_tool(parse_paper_requirements)
              -> 返回 spec + completeness 检查
              -> 如果 incomplete: 返回 clarification_questions，中断流程
           2. ToolGuard.run_tool(query_question_bank)
           3. ToolGuard.run_tool(select_questions)
           4. ToolGuard.run_tool(generate_questions)       -- 补题
           5. ToolGuard.run_tool(generate_answers)         -- 答案解析
           6. ToolGuard.run_tool(build_paper)              -- 组装试卷（预览版）
        -> 返回 { paper_id, title, preview, ... }          // 未持久化
  -> 前端展示预览，用户可：接受 / 修改 / 拒绝
```

### 3.2 用户接受后保存

```text
POST /api/ai/query  { query_text: "接受试卷", context: { action: "save_paper", paper_id: "..." } }
  -> SmallModelIntentClient.recognize()
     intent_type = "save_paper"
  -> MathAgent.run()
     -> get_skill("paper_generation").save_paper(paper_id, context)
        -> ToolGuard.run_tool(save_paper, { paper_id, user_id, user_profile_id })
           -> 写入 papers 表 + content_assets 索引 + OSS 上传
        -> 返回 { saved: true, paper_id, oss_key }
```

### 3.3 特殊考试模板——路由分离

中考、高考等标准化考试有固定的试卷结构（题型、题量、分值、时间），不需要解析用户需求或从题库筛选，而是按固定模板 + 考纲知识点直接生成。它们在意图识别时路由到**独立的 Skill**。

```text
POST /api/ai/query  { query_text: "生成一份高考数学试卷" }
  -> SmallModelIntentClient.recognize()
     intent_type = "math_paper_generation"
     paper_exam_type = "gaokao"                  // 识别到"高考"关键词
     target_agent = "math_agent"
  -> MathAgent.run()
     intent_type == "math_paper_generation"
     exam_type == "gaokao"
     -> get_skill("gaokao_paper_generation").execute(context)
        -> GaokaoPaperGenerationSkill.execute()
           1. ToolGuard.run_tool(get_exam_template, {"exam_type": "gaokao", "grade": ...})
              -> 返回固定模板：题型结构、分值分布、时间限制
           2. ToolGuard.run_tool(query_question_bank)         -- 按模板知识点查题库
           3. ToolGuard.run_tool(select_questions)           -- 按模板比例筛选
           4. ToolGuard.run_tool(generate_questions)          -- LLM 补题
           5. ToolGuard.run_tool(generate_answers)
           6. ToolGuard.run_tool(build_paper)                -- 按模板格式组装
        -> 返回 { paper_id, title, preview, template: "gaokao" }
```

```text
POST /api/ai/query  { query_text: "生成一份中考数学试卷" }
  -> 同理路由到 get_skill("zhongkao_paper_generation").execute(context)
```

MathAgent 调度逻辑扩展：

```python
# app/agents/math_agent.py — MathAgent.run() 内部
if intent_type == "math_paper_generation":
    exam_type = context.get("intent", {}).get("paper_exam_type", "")
    if exam_type == "gaokao":
        skill_name = "gaokao_paper_generation"
    elif exam_type == "zhongkao":
        skill_name = "zhongkao_paper_generation"
    else:
        skill_name = "paper_generation"
elif intent_type == "save_paper":
    skill_name = "paper_generation"  # save_paper 复用 paper_generation 的保存方法
elif intent_type == "math_lesson_plan_generation":
    skill_name = "lesson_plan_generation"
else:
    skill_name = "math_knowledge_websearch"

return get_skill(skill_name).execute(context)
```

---

## 4. 数据流转流程详图

### 4.1 全链路数据流转

```mermaid
sequenceDiagram
    autonumber

    participant FE as 前端/后端<br/>调用方
    participant QS as QueryService<br/>主编排
    participant PE as PromptExtractor<br/>提示词抽取
    participant SM as SmallModelIntentClient<br/>意图识别
    participant IR as IntentRouter<br/>置信度路由
    participant MA as MathAgent<br/>领域调度
    participant SR as SkillRegistry<br/>Skill 注册表
    participant SK as PaperGenerationSkill<br/>组卷 Skill
    participant TG as ToolGuard<br/>敏感操作保护
    participant TR as ToolRegistry<br/>Tool 注册表
    participant T1 as parse_paper_requirements<br/>需求解析 Tool
    participant T2 as query_question_bank<br/>题库检索 Tool
    participant T3 as select_questions<br/>筛选排序 Tool
    participant T4 as generate_questions<br/>LLM 补题 Tool
    participant T5 as generate_answers<br/>答案解析 Tool
    participant T6 as build_paper<br/>试卷组装 Tool
    participant T7 as save_paper<br/>保存 Tool
    participant DB as PostgreSQL
    participant OSS as MinIO / OSS
    participant LLM as LLM 服务<br/>deepseeek-ve-pro
    participant LOG as 日志层<br/>process_logs / operation_logs

    FE->>QS: POST /api/ai/query<br/>{user_id, session_id, query_text, stream, context}

    Note over QS: Step 1 — Query 落库
    QS->>DB: INSERT INTO queries<br/>(request_id, user_id, session_id, query_text)
    DB-->>QS: query_id
    QS->>LOG: operation_log: query_created

    Note over QS: Step 1.5 — 查询用户画像
    QS->>DB: SELECT FROM student_profiles<br/>WHERE user_id = ...
    DB-->>QS: {user_profile_id, grade, subject_weaknesses,<br/>subject_strengths, recent_knowledge_points}

    Note over QS,PE: Step 2 — 提示词抽取
    QS->>PE: extract(raw_prompt, context)
    PE-->>QS: PromptExtractionResult<br/>{raw_prompt, extracted_prompt, keywords, related_asset_ids}
    QS->>DB: INSERT INTO prompt_extractions
    QS->>LOG: process_log: prompt_extraction completed

    Note over QS,SM: Step 3 — 意图识别
    QS->>SM: recognize(extracted_prompt)
    SM->>SM: 关键词匹配:<br/>"试卷"/"组卷"/"paper" → math_paper_generation<br/>"高考" → exam_type=gaokao<br/>"中考" → exam_type=zhongkao
    SM-->>QS: IntentRecognitionResult<br/>{intent_type, confidence=0.9,<br/>route_advice, paper_exam_type}
    QS->>IR: resolve_agent_name(result)
    IR-->>QS: "math_agent" (confidence ≥ 0.6)
    QS->>DB: INSERT INTO intent_logs
    QS->>LOG: process_log: intent_recognition completed

    Note over QS,MA: Step 4 — Agent 调度
    QS->>DB: INSERT INTO agent_runs<br/>(agent_name=math_agent, intent_type, input_json)
    DB-->>QS: agent_run_id
    QS->>LOG: operation_log: agent_started

    QS->>SR: get_agent("math_agent")
    SR-->>QS: MathAgent 实例
    QS->>MA: run(context)<br/>{request_id, query_id, agent_run_id,<br/>user_id, user_profile_id, user_info,<br/>query_text, intent:{...}, context:{...}}

    alt exam_type == "gaokao"
        MA->>SR: get_skill("gaokao_paper_generation")
    else exam_type == "zhongkao"
        MA->>SR: get_skill("zhongkao_paper_generation")
    else intent_type == "save_paper"
        MA->>SR: get_skill("paper_generation")
        Note over MA,SK: save_paper 使用 paper_generation._save_paper()
    else 通用组卷
        MA->>SR: get_skill("paper_generation")
    end

    SR-->>MA: Skill 实例
    MA->>SK: execute(context)

    Note over SK,T6: === 组卷预览阶段 (preview) ===

    Note over SK,T1: Step 5 — 需求解析
    SK->>TR: get_tool("parse_paper_requirements")
    TR-->>SK: ParsePaperRequirementsTool
    SK->>TG: run_tool(tool, {query_text, user_info, user_profile_id})
    TG->>TG: is_sensitive? → false → 放行
    TG->>T1: run(arguments)
    T1->>T1: 构造 prompt (含 user_info)
    T1->>LLM: generate_text(system_prompt + query_text)
    LLM-->>T1: raw JSON
    T1->>T1: json.loads + _check_completeness()

    alt 参数不完整
        T1-->>TG: ToolResult{success=true, status="executed",<br/>data:{complete:false, clarification_questions:[...]}}
        TG-->>SK: ToolResult
        SK-->>MA: {status:"need_clarification", clarification_questions:[...]}
        MA-->>QS: result
        QS->>DB: INSERT INTO answers (result_json)
        QS->>LOG: process_log: query_completed (need_clarification)
        QS-->>FE: AnswerResponse{data:{status:"need_clarification", ...}}
        Note over FE: 前端渲染反问问题<br/>用户选择后重新发起 Query
    else 参数完整
        T1-->>TG: ToolResult{data:{complete:true, partial_spec:{...}}}
        TG-->>SK: ToolResult (spec)
    end

    Note over SK,T2: Step 6 — 题库检索
    SK->>TR: get_tool("query_question_bank")
    TR-->>SK: QueryQuestionBankTool
    SK->>TG: run_tool(tool, {knowledge_points, question_types, difficulty_distribution})
    TG->>TG: is_sensitive? → false → 放行
    TG->>T2: run(arguments)
    T2->>DB: SELECT * FROM questions<br/>WHERE knowledge_point_id = ANY(...)<br/>AND question_type = ANY(...)<br/>AND difficulty = ANY(...)<br/>ORDER BY usage_count ASC, last_used_at ASC
    DB-->>T2: [Question rows × N]
    T2-->>TG: ToolResult{data:{questions:[...], total_candidates:N}}
    TG-->>SK: ToolResult (candidates)

    Note over SK,T3: Step 7 — 筛选排序
    SK->>TR: get_tool("select_questions")
    TR-->>SK: SelectQuestionsTool
    SK->>TG: run_tool(tool, {candidates, requirements, strategy:"coverage_first"})
    TG->>T3: run(arguments)
    T3->>T3: 按知识点覆盖优先排序<br/>去重、按题型分组<br/>检测缺口: 某知识点+难度无候选
    T3-->>TG: ToolResult{data:{confirmed:[...], gaps:[...], knowledge_coverage:{...}}}
    TG-->>SK: ToolResult (selection)

    opt 存在缺口 (gaps 非空)
        Note over SK,T4: Step 8 — LLM 补题
        SK->>TR: get_tool("generate_questions")
        TR-->>SK: GenerateQuestionsTool
        SK->>TG: run_tool(tool, {gaps:[{kp, type, diff, count}], subject, grade})
        TG->>T4: run(arguments)
        loop 每个缺口的每道题
            T4->>LLM: generate_text(GEN_QUESTION_PROMPT, question_spec)
            LLM-->>T4: JSON {content, question_type, difficulty, ...}
            T4->>T4: 加标记 source="llm_generated", generated_at=now()
        end
        T4-->>TG: ToolResult{data:{questions:[...], count:N}}
        TG-->>SK: ToolResult (generated)
    end

    Note over SK,T5: Step 9 — 答案解析
    SK->>SK: all_questions = confirmed + generated
    SK->>TR: get_tool("generate_answers")
    TR-->>SK: GenerateAnswersTool
    SK->>TG: run_tool(tool, {questions: all_questions})
    TG->>T5: run(arguments)
    loop 每道题
        T5->>LLM: generate_text(GEN_ANSWER_PROMPT, question_content)
        LLM-->>T5: JSON {correct_answer, steps, key_formulas, ...}
    end
    T5-->>TG: ToolResult{data:{answers:[{question_id, ...}], count:N}}
    TG-->>SK: ToolResult (answers)

    Note over SK,T6: Step 10 — 试卷组装（预览版）
    SK->>TR: get_tool("build_paper")
    TR-->>SK: BuildPaperTool
    SK->>TG: run_tool(tool, {title, questions, answers, knowledge_coverage, ...})
    TG->>T6: run(arguments)
    T6->>T6: _build_json() → paper_json (学生版)<br/>_build_markdown() → markdown (教师版)<br/>_summarize_sections() → sections 摘要<br/>生成 paper_id = "paper_xxxx"
    T6-->>TG: ToolResult{data:{paper_json, markdown, sections}}
    TG-->>SK: ToolResult (paper)

    Note over SK: 组装最终输出（不持久化）
    SK-->>MA: {paper_id, title, status:"preview",<br/>sections, preview:markdown, paper_json,<br/>knowledge_coverage, llm_generated_count}
    MA-->>QS: result

    Note over QS,DB: Step 11 — 落库 Answer
    QS->>DB: INSERT INTO answers<br/>(request_id, query_id, result_json)
    DB-->>QS: answer_id
    QS->>LOG: process_log: query_flow completed<br/>operation_log: query_completed

    QS-->>FE: AnswerResponse<br/>{request_id, answer_id, success:true,<br/>data:{paper_id, status:"preview", preview:markdown, ...}}

    Note over FE: 前端渲染试卷预览<br/>用户可：接受 / 修改 / 拒绝

    Note over SK,T7: === 用户确认保存阶段 ===

    alt 用户接受试卷
        FE->>QS: POST /api/ai/query<br/>{query_text:"接受试卷",<br/>context:{action:"save_paper",<br/>paper_id, paper_json, markdown, title}}
        Note over QS,MA: 再次走意图识别 → MathAgent →<br/>intent_type="save_paper" → _save_paper()

        MA->>SK: _save_paper(context)
        SK->>TR: get_tool("save_paper")
        TR-->>SK: SavePaperTool
        SK->>TG: run_tool(tool, {paper_id, title, paper_json, markdown, user_id, user_profile_id})
        TG->>TG: is_sensitive? → true → 创建授权
        TG->>DB: INSERT INTO sensitive_approvals<br/>(approval_id, tool_name, user_id, status=pending)
        TG-->>SK: ToolResult{status:"pending_approval", approval_id}

        Note over SK,FE: 通知用户确认敏感操作
        SK-->>FE: {status:"pending_approval", approval_id}
        FE->>FE: POST /api/approval/{approval_id}/confirm

        Note over TG,T7: 授权通过后执行
        TG->>T7: run(arguments)
        T7->>OSS: upload(papers/{paper_id}/paper.json, paper_json)
        T7->>OSS: upload(papers/{paper_id}/paper.md, markdown)
        OSS-->>T7: {oss_key_json, oss_key_md}
        T7->>DB: INSERT INTO papers<br/>(id, title, content_json, answer_json, markdown,<br/>oss_key_json, oss_key_md, question_ids,<br/>knowledge_coverage, status="saved", created_by)
        T7->>DB: INSERT INTO content_assets<br/>(kind="paper", asset_id, bucket_name, object_key)
        T7-->>TG: ToolResult{data:{paper_id, oss_key, saved_at}}
        TG-->>SK: ToolResult (saved)
        SK-->>QS: {paper_id, status:"saved", oss_key}
        QS-->>FE: AnswerResponse{data:{status:"saved", paper_id, oss_key}}
    else 用户拒绝试卷
        Note over FE: 不调用保存<br/>preview 数据内存过期
    end
```

### 4.2 意图路由分支

```mermaid
graph TB
    INTENT["SmallModelIntentClient.recognize()"]

    INTENT -->|"含 '高考'"| GAOKAO["intent_type = math_paper_generation<br/>paper_exam_type = gaokao"]
    INTENT -->|"含 '中考'"| ZHONGKAO["intent_type = math_paper_generation<br/>paper_exam_type = zhongkao"]
    INTENT -->|"含 '试卷/组卷'"| NORMAL["intent_type = math_paper_generation<br/>paper_exam_type = null"]
    INTENT -->|"含 '接受/保存试卷'"| SAVE["intent_type = save_paper"]
    INTENT -->|"其他数学关键词"| OTHER["intent_type = math_knowledge_learning"]

    GAOKAO --> MA["MathAgent.run()"]
    ZHONGKAO --> MA
    NORMAL --> MA
    SAVE --> MA
    OTHER --> MA

    MA -->|"exam_type == gaokao"| SK1["GaokaoPaperGenerationSkill<br/>→ get_exam_template(gaokao)<br/>→ 固定模板: 8单选+3多选+3填空+5解答<br/>→ query_question_bank<br/>→ select_questions<br/>→ build_paper"]
    MA -->|"exam_type == zhongkao"| SK2["ZhongkaoPaperGenerationSkill<br/>→ get_exam_template(zhongkao)<br/>→ 固定模板<br/>→ ...同上"]
    MA -->|"intent_type == save_paper"| SK3["PaperGenerationSkill._save_paper()<br/>→ save_paper Tool"]
    MA -->|"默认"| SK4["PaperGenerationSkill.execute()<br/>→ parse_paper_requirements<br/>→ query_question_bank<br/>→ select_questions<br/>→ build_paper"]

    SK1 --> OUT["返回预览 / 反问"]
    SK2 --> OUT
    SK3 --> OUT2["返回保存结果"]
    SK4 --> OUT
```

### 4.3 参数完整性检查与反问流程

```mermaid
graph TB
    INPUT["用户 query_text<br/>+ user_info 画像"]
    PARSE["parse_paper_requirements<br/>LLM 提取参数 + 规则校验"]

    INPUT --> PARSE

    PARSE --> CHECK{"_check_completeness()<br/>三个关键字段是否完整?"}

    CHECK -->|"knowledge_points 为空"| Q1["生成澄清问题:<br/>'请问您希望覆盖哪些知识点?'<br/>type: multi_select<br/>options: [函数, 几何, 数列, ...]"]
    CHECK -->|"difficulty_distribution 为空"| Q2["生成澄清问题:<br/>'请问整体难度如何设定?'<br/>type: single_select<br/>options: [偏基础, 中等, 偏难]"]
    CHECK -->|"question_types.count 为空"| Q3["生成澄清问题:<br/>'请选择题量范围?'<br/>type: single_select<br/>options: [小测5-10, 单元10-20, 综合20-30]"]
    CHECK -->|"全部完整"| PASS["complete: true<br/>返回 partial_spec"]

    Q1 --> INCOMPLETE["complete: false<br/>返回 clarification_questions"]
    Q2 --> INCOMPLETE
    Q3 --> INCOMPLETE

    INCOMPLETE --> SKILL_CHECK["PaperGenerationSkill<br/>检测 spec.data.complete == false"]
    SKILL_CHECK --> RETURN_Q["中断流程<br/>return {status: 'need_clarification',<br/>clarification_questions: [...]}"]
    RETURN_Q --> FE["前端渲染反问组件<br/>用户选择后重新 POST /api/ai/query<br/>将选择结果拼入 query_text"]

    PASS --> NEXT["进入下一步:<br/>query_question_bank"]
```

### 4.4 save_paper 敏感操作授权流程

```mermaid
graph TB
    ACCEPT["用户在前端点击'接受试卷'"]
    ACCEPT --> FE_SEND["POST /api/ai/query<br/>{query_text:'接受试卷',<br/>context:{action:'save_paper',<br/>paper_id, paper_json, markdown, title}}"]

    FE_SEND --> INTENT2["SmallModelIntentClient<br/>识别到 '接受'/'保存'<br/>→ intent_type = save_paper"]

    INTENT2 --> AGENT["MathAgent<br/>→ paper_generation._save_paper()"]

    AGENT --> GUARD["ToolGuard.run_tool(save_paper, ...)"]

    GUARD --> CHECK2{"is_sensitive?<br/>save_paper.is_sensitive = true"}

    CHECK2 -->|"是"| REG["检查 sensitive_registry<br/>'save_paper' 在 SENSITIVE_TOOLS 中"]

    REG --> CREATE["ApprovalService.create_approval()<br/>→ INSERT INTO sensitive_approvals<br/>(approval_id, tool_name='save_paper',<br/>user_id, status='pending_approval')"]

    CREATE --> RETURN_AUTH["返回 ToolResult<br/>{status:'pending_approval',<br/>approval_id,<br/>error:{code:'APPROVAL_REQUIRED'}}"]

    RETURN_AUTH --> FE_AUTH["前端收到 pending_approval<br/>弹出授权确认框<br/>'是否保存当前试卷?'"]

    FE_AUTH --> USER_CHOICE{"用户选择"}

    USER_CHOICE -->|"确认"| CONFIRM["POST /api/approval/{approval_id}/confirm"]
    USER_CHOICE -->|"取消"| CANCEL["POST /api/approval/{approval_id}/cancel"]

    CONFIRM --> APPROVE["ApprovalService.approve(approval_id)<br/>→ UPDATE sensitive_approvals<br/>SET status='approved'"]
    APPROVE --> EXEC["恢复执行 save_paper.run()"]

    CANCEL --> REJECT["ApprovalService.reject(approval_id)<br/>→ UPDATE sensitive_approvals<br/>SET status='rejected'"]
    REJECT --> DONE_CANCEL["返回 {status:'cancelled'}"]

    EXEC --> UPLOAD["上传 OSS + 写 papers 表<br/>+ 写 content_assets 索引"]
    UPLOAD --> DONE["返回 {status:'saved', paper_id, oss_key}"]
```

### 4.5 数据库写入时序

```mermaid
sequenceDiagram
    autonumber

    participant QS as QueryService
    participant SK as Skill
    participant DB as PostgreSQL

    Note over QS,DB: 查询阶段

    QS->>DB: INSERT INTO queries<br/>(request_id, user_id, session_id, query_text)
    DB-->>QS: query_id

    QS->>DB: INSERT INTO prompt_extractions<br/>(request_id, query_id, raw_prompt, extracted_prompt, keywords)

    QS->>DB: INSERT INTO intent_logs<br/>(request_id, query_id, extraction_id,<br/>model_name, intent_type, confidence, route_advice_json)

    QS->>DB: INSERT INTO agent_runs<br/>(request_id, query_id, user_id,<br/>intent_type, target_agent, input_json)
    DB-->>QS: agent_run_id

    Note over SK,DB: 执行阶段（只读）

    SK->>DB: SELECT FROM questions<br/>WHERE knowledge_point_id = ANY(...) AND ...

    Note over SK,DB: 结果落库（预览不写 papers）

    SK->>DB: INSERT INTO process_logs<br/>(request_id, agent_run_id, stage, module_name, input_json, output_json)

    QS->>DB: INSERT INTO answers<br/>(request_id, query_id, result_json)
    DB-->>QS: answer_id

    Note over QS,DB: 保存阶段（用户确认后）

    SK->>DB: INSERT INTO sensitive_approvals<br/>(approval_id, tool_name='save_paper', user_id, status)

    SK->>DB: INSERT INTO papers<br/>(id, title, content_json, answer_json, markdown,<br/>oss_key_json, oss_key_md, question_ids, knowledge_coverage,<br/>status='saved', created_by)

    SK->>DB: INSERT INTO content_assets<br/>(kind='paper', asset_id=papers.id, bucket_name, object_key, ...)
```

### 4.6 context 结构在各层传递

```mermaid
graph LR
    subgraph A["QueryService 组装"]
        C1["{<br/>request_id<br/>query_id<br/>user_id<br/>user_profile_id  ← 新增<br/>user_info:            ← 新增<br/>  grade<br/>  subject_weaknesses<br/>  subject_strengths<br/>  recent_knowledge_points<br/>query_text<br/>intent: {...}<br/>context: {...}<br/>}"]
    end

    subgraph B["MathAgent 接收"]
        C2["= 同 QueryService 传入<br/>+ agent_run_id"]
    end

    subgraph C["PaperGenerationSkill 接收"]
        C3["= 同 MathAgent 传入<br/>Skill 从中提取:<br/>  query_text → parse_paper_requirements<br/>  user_info → 需求智能补全<br/>  user_id → 试卷保存时关联<br/>  user_profile_id → 试卷保存时关联"]
    end

    subgraph D["Tool 接收"]
        C4["各 Tool 从 arguments 中<br/>提取所需字段:<br/>  parse_paper_requirements:<br/>    query_text, user_info<br/>  query_question_bank:<br/>    knowledge_points, types, difficulty<br/>  save_paper:<br/>    paper_id, user_id, user_profile_id"]
    end

    A --> B --> C --> D
```

### 4.7 关键数据结构快照

**QueryRequest（入站）**

```json
{
    "user_id": "u_001",
    "session_id": "sess_xxx",
    "query_text": "生成一份高一函数单元测试卷，重点考单调性和奇偶性",
    "stream": false,
    "context": {}
}
```

**context（QueryService 组装后传入 Agent）**

```json
{
    "request_id": "req_abc123",
    "query_id": "q_456",
    "agent_run_id": "ar_789",
    "user_id": "u_001",
    "user_profile_id": "prof_001",
    "user_info": {
        "grade": "高一",
        "subject_strengths": ["不等式", "集合"],
        "subject_weaknesses": ["函数的单调性", "奇偶性判断"],
        "recent_knowledge_points": ["kp_func_001", "kp_func_002"],
        "learning_style": "visual"
    },
    "query_text": "生成一份高一函数单元测试卷，重点考单调性和奇偶性",
    "intent": {
        "intent_type": "math_paper_generation",
        "confidence": 0.9,
        "paper_exam_type": null,
        "route_advice": {
            "target_agent": "math_agent",
            "fallback_agent": "general_learning_agent"
        }
    },
    "context": {}
}
```

**spec（parse_paper_requirements 输出，complete=true）**

```json
{
    "complete": true,
    "partial_spec": {
        "title": "高一数学——函数单调性与奇偶性单元测试",
        "subject": "math",
        "grade": "高一",
        "knowledge_points": ["kp_func_001", "kp_func_002"],
        "question_types": [
            {"type": "choice", "count": 8, "score_per": 5},
            {"type": "fill_blank", "count": 4, "score_per": 5},
            {"type": "short_answer", "count": 3, "score_per": 15},
            {"type": "proof", "count": 1, "score_per": 15}
        ],
        "difficulty_distribution": {"basic": 0.4, "medium": 0.4, "hard": 0.2},
        "total_score": 120,
        "time_limit_minutes": 90
    },
    "clarification_questions": []
}
```

**预览输出（Skill 返回，status=preview）**

```json
{
    "paper_id": "paper_a1b2c3d4e5f6",
    "title": "高一数学——函数单调性与奇偶性单元测试",
    "status": "preview",
    "sections": [
        {"name": "一、选择题", "type": "choice", "count": 8, "total_score": 40},
        {"name": "二、填空题", "type": "fill_blank", "count": 4, "total_score": 20},
        {"name": "三、解答题", "type": "short_answer", "count": 3, "total_score": 45},
        {"name": "四、证明题", "type": "proof", "count": 1, "total_score": 15}
    ],
    "preview": "# 高一数学——函数单调性与奇偶性单元测试\n\n## 一、选择题\n...",
    "paper_json": "{...}",
    "knowledge_coverage": {
        "kp_func_001": {"total": 5, "covered": 5},
        "kp_func_002": {"total": 3, "covered": 3}
    },
    "llm_generated_count": 2
}
```

**保存输出（save_paper 完成后）**

```json
{
    "paper_id": "paper_a1b2c3d4e5f6",
    "status": "saved",
    "oss_key": "papers/paper_a1b2c3d4e5f6/paper.json",
    "saved_at": "2026-07-02T15:30:00Z"
}
```

**高考模板（get_exam_template 返回）**

```json
{
    "exam_type": "gaokao",
    "variant": "new_gaokao",
    "total_score": 150,
    "time_limit_minutes": 120,
    "sections": [
        {"name": "单项选择题", "type": "choice", "count": 8, "score_per": 5, "total": 40},
        {"name": "多项选择题", "type": "multi_choice", "count": 3, "score_per": 6, "total": 18},
        {"name": "填空题", "type": "fill_blank", "count": 3, "score_per": 5, "total": 15},
        {"name": "解答题", "type": "short_answer", "count": 5, "score_per": [13, 15, 15, 17, 17], "total": 77}
    ],
    "knowledge_points": ["kp_func", "kp_geometry", "kp_probability", "kp_sequence", "kp_trigonometry", "kp_vector", "kp_derivative", "kp_conic", "kp_solid_geometry"],
    "difficulty_distribution": {"basic": 0.3, "medium": 0.4, "hard": 0.3}
}
```

---

## 5. Skill 层设计

### 5.1 Skill 总览

| Skill | 意图 | 说明 |
| --- | --- | --- |
| `paper_generation` | `math_paper_generation`（通用） | 通用组卷：需求解析→题库筛选→补题→组装→预览 |
| `gaokao_paper_generation` | `math_paper_generation` + `exam_type=gaokao` | 高考固定模板组卷 |
| `zhongkao_paper_generation` | `math_paper_generation` + `exam_type=zhongkao` | 中考固定模板组卷 |

`paper_generation` 同时承担 `save_paper` 意图的保存逻辑（通过 `save()` 方法或内部分支）。

### 5.2 PaperGenerationSkill（通用组卷 + 保存）

**当前实现**：[app/skills/paper_generation.py](../app/skills/paper_generation.py) — 仅透传 `generate_document`。

**目标实现**：编排 6 个 Tool 完成组卷预览 + 1 个保存 Tool 在用户确认后入库。

```
class PaperGenerationSkill(BaseSkill):
    name = "paper_generation"

    def execute(self, context: dict) -> dict:
        intent_type = context.get("intent", {}).get("intent_type", "")
        if intent_type == "save_paper":
            return self._save_paper(context)

        guard = ToolGuard()

        # Step 1 — 需求解析 + 缺参检测
        # 从用户自然语言中提取组卷参数。结合 user_info 中的年级、薄弱知识点
        # 等信息做智能补全。关键参数（难度、题量、知识点）缺省时返回澄清问题。
        spec = guard.run_tool(
            get_tool("parse_paper_requirements"),
            {"query_text": context["query_text"],
             "user_info": context.get("user_info"),
             "user_profile_id": context.get("user_profile_id"),
             "context": context}
        )

        # 如果需求不完整，中断流程并向用户提问。
        if not spec.data.get("complete", True):
            return {
                "status": "need_clarification",
                "clarification_questions": spec.data["clarification_questions"],
                "partial_spec": spec.data.get("partial_spec"),
            }

        # Step 2 — 题库检索
        candidates = guard.run_tool(
            get_tool("query_question_bank"),
            {"knowledge_points": spec.data["knowledge_points"],
             "question_types": spec.data["question_types"],
             "difficulty_distribution": spec.data["difficulty_distribution"]}
        )

        # Step 3 — 题目筛选与排序
        selection = guard.run_tool(
            get_tool("select_questions"),
            {"candidates": candidates.data["questions"],
             "requirements": spec.data,
             "strategy": "coverage_first"}
        )

        # Step 4 — LLM 补题
        if selection.data.get("gaps"):
            generated = guard.run_tool(
                get_tool("generate_questions"),
                {"gaps": selection.data["gaps"],
                 "subject": spec.data["subject"],
                 "grade": spec.data["grade"]}
            )
        else:
            generated = None

        # Step 5 — 答案解析生成
        all_questions = selection.data["confirmed"] + (
            generated.data["questions"] if generated else []
        )
        answers = guard.run_tool(
            get_tool("generate_answers"),
            {"questions": all_questions}
        )

        # Step 6 — 试卷组装（预览版，不持久化）
        paper = guard.run_tool(
            get_tool("build_paper"),
            {"title": spec.data["title"],
             "subtitle": spec.data.get("subtitle"),
             "questions": all_questions,
             "answers": answers.data["answers"],
             "knowledge_coverage": selection.data["knowledge_coverage"],
             "total_score": spec.data["total_score"],
             "time_limit_minutes": spec.data.get("time_limit_minutes", 120)}
        )

        paper_id = f"paper_{uuid4().hex[:12]}"
        output = {
            "paper_id": paper_id,
            "title": spec.data["title"],
            "status": "preview",                  # 预览态，未保存
            "sections": paper.data["sections"],
            "preview": paper.data["markdown"],    # 前端渲染预览
            "paper_json": paper.data["paper_json"],
            "knowledge_coverage": selection.data["knowledge_coverage"],
            "llm_generated_count": len(generated.data["questions"]) if generated else 0,
        }
        self._log_process(context, output)
        return output

    def _save_paper(self, context: dict) -> dict:
        """用户确认后保存试卷。"""
        paper_id = context.get("paper_id")
        paper_json = context.get("paper_json")
        markdown = context.get("markdown")
        title = context.get("title", "")

        guard = ToolGuard()
        saved = guard.run_tool(
            get_tool("save_paper"),
            {"paper_id": paper_id,
             "title": title,
             "paper_json": paper_json,
             "markdown": markdown,
             "user_id": context.get("user_id"),
             "user_profile_id": context.get("user_profile_id")}
        )
        return {
            "paper_id": paper_id,
            "status": "saved",
            "oss_key": saved.data["oss_key"],
            "saved_at": saved.data["saved_at"],
        }
```

### 5.3 组卷参数规范 + 缺参检测

`parse_paper_requirements` 输出增加 `complete` 和 `clarification_questions`：

```
{
    "complete": false,                          // 需求是否完整
    "partial_spec": {
        "title": "数学试卷",
        "subject": "math",
        "grade": "高一",
        "knowledge_points": [],                 // 未指定 → 需反问
        "question_types": [
            {"type": "choice", "count": null, "score_per": 5},  // 题量未指定
        ],
        "difficulty_distribution": null,        // 未指定 → 需反问
        "total_score": 150,
        "time_limit_minutes": 120
    },
    "clarification_questions": [
        {
            "question": "请问您希望覆盖哪些知识点？",
            "field": "knowledge_points",
            "type": "multi_select",
            "options": ["函数", "几何", "数列", "概率统计", "三角函数", "向量"]
        },
        {
            "question": "请选择题量范围？",
            "field": "question_count",
            "type": "single_select",
            "options": ["5-10题（小测）", "10-20题（单元）", "20-30题（综合）"]
        },
        {
            "question": "请选择整体难度？",
            "field": "difficulty_distribution",
            "type": "single_select",
            "options": ["偏基础（基础60% 中等30% 困难10%）",
                        "中等（基础35% 中等40% 困难25%）",
                        "偏难（基础20% 中等40% 困难40%）"]
        }
    ]
}
```

完整时：

```
{
    "complete": true,
    "partial_spec": {
        "title": "高一数学函数单元测试卷",
        "knowledge_points": ["kp_func_001", "kp_func_002"],
        "question_types": [{"type": "choice", "count": 10, "score_per": 5}, ...],
        "difficulty_distribution": {"basic": 0.5, "medium": 0.3, "hard": 0.2},
        ...
    },
    "clarification_questions": []
}
```

### 5.4 GaokaoPaperGenerationSkill（高考模板）

高考数学试卷有固定结构，不经过 `parse_paper_requirements` 和 `select_questions` 的灵活性逻辑，而是直接读取模板。

```
class GaokaoPaperGenerationSkill(BaseSkill):
    name = "gaokao_paper_generation"

    def execute(self, context: dict) -> dict:
        guard = ToolGuard()

        # Step 1 — 获取固定模板（全国卷 / 新高考卷可选）
        template = guard.run_tool(
            get_tool("get_exam_template"),
            {"exam_type": "gaokao",
             "grade": context.get("user_info", {}).get("grade", "高三"),
             "variant": context.get("context", {}).get("exam_variant", "new_gaokao")}
            # new_gaokao / national_i / national_ii
        )

        # Step 2-5 与通用 Skill 相同，但使用模板中的固定题型结构和分值
        candidates = guard.run_tool(
            get_tool("query_question_bank"),
            {"knowledge_points": template.data["knowledge_points"],
             "question_types": template.data["question_types"],
             "difficulty_distribution": template.data["difficulty_distribution"]}
        )
        # ... 后续流程与通用 Skill 相同 ...
```

**高考模板数据结构**（`get_exam_template` 返回）：

```
{
    "exam_type": "gaokao",
    "variant": "new_gaokao",                  // 新高考 I 卷
    "title": "普通高等学校招生全国统一考试（数学）",
    "total_score": 150,
    "time_limit_minutes": 120,
    "sections": [
        {
            "name": "单项选择题",
            "type": "choice",
            "count": 8,
            "score_per": 5,
            "total": 40,
            "difficulty": ["basic", "medium"]
        },
        {
            "name": "多项选择题",
            "type": "multi_choice",
            "count": 3,
            "score_per": 6,
            "total": 18,
            "difficulty": ["medium"]
        },
        {
            "name": "填空题",
            "type": "fill_blank",
            "count": 3,
            "score_per": 5,
            "total": 15,
            "difficulty": ["medium", "hard"]
        },
        {
            "name": "解答题",
            "type": "short_answer",
            "count": 5,
            "score_per": [13, 15, 15, 17, 17],
            "total": 77,
            "difficulty": ["medium", "hard", "hard", "hard", "hard"]
        }
    ],
    "knowledge_points": [                      // 高考考纲全部知识点
        "kp_func", "kp_geometry", "kp_probability",
        "kp_sequence", "kp_trigonometry", "kp_vector",
        "kp_derivative", "kp_conic", "kp_solid_geometry"
    ],
    "difficulty_distribution": {"basic": 0.3, "medium": 0.4, "hard": 0.3}
}
```

### 5.5 ZhongkaoPaperGenerationSkill（中考模板）

与高考类似，使用中考固定模板。结构与上述一致，差异在模板数据：题型为单选/填空/解答，满分通常为 120 或 150（按省份），知识点范围是初中数学考纲。

---

## 6. Tool 层设计

### 6.1 新增 Tool 总览

| Tool 名称 | 类型 | is_sensitive | 说明 |
| --- | --- | --- | --- |
| `parse_paper_requirements` | LLM 调用 | false | 提取组卷参数 + 缺参检测 + 生成澄清问题 |
| `get_exam_template` | 配置读取 | false | 返回中考/高考等固定考试模板 |
| `query_question_bank` | DB 查询 | false | 按知识点/题型/难度检索候选题目 |
| `select_questions` | 算法 | false | 对候选题目排序筛选并检测缺口 |
| `generate_questions` | LLM 调用 | false | 调用 LLM 生成缺口题目 |
| `generate_answers` | LLM 调用 | false | 为题目生成参考答案与详细解析 |
| `build_paper` | 格式化 | false | 组装结构化试卷 JSON + Markdown（预览） |
| `save_paper` | DB + OSS | **true** | 用户确认后，试卷入库 + 写 OSS + 更新 content_assets |

### 6.2 parse_paper_requirements（新增）

**职责**：调用 LLM 将用户自然语言转换为组卷参数。结合 `user_info`（年级、薄弱知识点）做智能补全。关键参数缺省时返回 `complete: false` 和澄清问题列表。

```
class ParsePaperRequirementsTool(BaseTool):
    name = "parse_paper_requirements"
    is_sensitive = False

    def run(self, arguments: dict) -> ToolResult:
        query_text = arguments["query_text"]
        user_info = arguments.get("user_info", {})

        prompt = PAPER_REQUIREMENTS_SYSTEM_PROMPT
        # prompt 中注入 user_info 作为默认补全依据：
        #   - grade → 默认年级
        #   - subject_weaknesses → 建议强化知识点
        #   - recent_knowledge_points → 默认知识点范围

        llm = LlmService()
        if llm.is_configured():
            raw = llm.generate_text(query_text, system_prompt=prompt)
            spec = json.loads(raw)
        else:
            spec = self._fallback_parse(query_text, user_info)

        # 校验必填字段；缺失时 complete=false 并生成澄清问题
        completeness = self._check_completeness(spec)
        return ToolResult(success=True, status="executed",
                          data={**completeness}, ...)
```

**缺参判断规则**（`_check_completeness`）：

```
FIELDS_THAT_REQUIRE_CLARIFICATION = {
    "knowledge_points":    "请问您希望覆盖哪些知识点？",
    "question_types":      "请问您需要哪些题型？",
    "difficulty_distribution": "请问整体难度如何设定？",
}
# question_types 中任一 type 的 count 为 null 也触发该 type 的澄清
```

### 6.3 get_exam_template（新增）

**职责**：根据考试类型返回固定模板，纯配置读取，不调 LLM。模板存储在 YAML 配置或数据库中。

```
class GetExamTemplateTool(BaseTool):
    name = "get_exam_template"
    is_sensitive = False

    def run(self, arguments: dict) -> ToolResult:
        exam_type = arguments["exam_type"]       # gaokao / zhongkao
        variant = arguments.get("variant", "default")
        # 从 exam_templates 表或 YAML 配置读取
        template = TEMPLATE_REGISTRY[exam_type][variant]
        return ToolResult(success=True, status="executed", data=template, ...)
```

### 6.4 query_question_bank（新增）

**职责**：查询 PostgreSQL `questions` 表，返回候选题目。

```
class QueryQuestionBankTool(BaseTool):
    name = "query_question_bank"
    is_sensitive = False

    def run(self, arguments: dict) -> ToolResult:
        repo = QuestionRepository()
        questions = repo.query(
            knowledge_points=arguments["knowledge_points"],
            question_types=arguments["question_types"],
            difficulty_distribution=arguments["difficulty_distribution"],
            top_n_per_kp=arguments.get("top_n_per_kp", 20),
        )
        return ToolResult(success=True, status="executed",
                          data={"questions": questions, ...}, ...)
```

### 6.5 select_questions（新增）

**职责**：纯算法 Tool，排序、去重、按试卷结构分组，输出已确认列表和缺口。

策略：`coverage_first` / `difficulty_first` / `balanced`

### 6.6 generate_questions（新增）

**职责**：对缺口逐题调用 LLM 生成。标记 `source: "llm_generated"`。

### 6.7 generate_answers（新增）

**职责**：对每道题目生成参考答案和详细解析。

### 6.8 build_paper（新增）

**职责**：组装试卷 JSON + Markdown，纯算法 Tool。生成预览版，不持久化。

### 6.9 save_paper（新增——用户确认后保存）

**职责**：用户接受试卷后，将试卷写入 `papers` 表、上传 OSS、写 `content_assets` 索引。
因为涉及写入操作，`is_sensitive = True`，需经 ToolGuard 授权。

```
class SavePaperTool(BaseTool):
    name = "save_paper"
    is_sensitive = True

    def run(self, arguments: dict) -> ToolResult:
        paper_id = arguments["paper_id"]
        title = arguments["title"]
        paper_json = arguments["paper_json"]
        markdown = arguments["markdown"]
        user_id = arguments["user_id"]
        user_profile_id = arguments.get("user_profile_id")

        # 1. 上传 JSON 和 Markdown 到 MinIO/OSS
        oss_key_json = oss_service.upload(f"papers/{paper_id}/paper.json", paper_json)
        oss_key_md = oss_service.upload(f"papers/{paper_id}/paper.md", markdown)

        # 2. 写入 papers 表
        paper_repo.create(paper_id, title, paper_json, markdown,
                          oss_key_json, oss_key_md, user_id)

        # 3. 写入 content_assets 索引
        content_asset_repo.create(kind="paper", asset_id=paper_id, ...)

        return ToolResult(success=True, status="executed",
                          data={"paper_id": paper_id,
                                "oss_key": oss_key_json,
                                "saved_at": datetime.utcnow().isoformat()}, ...)
```

**保存格式**（待商榷）：

| 方案 | paper_json 内容 | 适用场景 |
| --- | --- | --- |
| A — 完整结构化 | 题干 + 答案 + 解析全部存入 JSONB | 支持在线考试、自动批改 |
| B — 题目索引分离 | JSON 仅存题目 ID 列表，题目内容实时查题库 | 题库更新后试卷自动同步 |
| C — 快照式 | JSON 存完整快照（题目内容 + 答案 + 解析），题库独立 | 试卷不可变，适合存档和打印 |

初步建议方案 **A + C 混合**：`paper_json` 存完整快照（学生版题目 + 教师版答案分离），同时 `question_ids` 保留题目引用以便追溯。

### 6.10 现有 Tool 复用

| Tool | 用途 | 改造 |
| --- | --- | --- |
| `generate_document` | 不再被组卷 Skill 直接调用 | 保留，供其他 Skill 使用 |
| `web_search` | 可选 — 搜索公开题库或同类试卷参考 | 无需改造 |
| `get_content_asset` | 读取已保存的试卷 | 升级为真实 DB 查询 |

---

## 7. 数据模型

### 7.1 questions（题库表）

```sql
CREATE TABLE questions (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    knowledge_point_id UUID NOT NULL REFERENCES knowledge_points(id),
    question_type   VARCHAR(32) NOT NULL,  -- choice / fill_blank / short_answer / proof / multi_choice
    difficulty      VARCHAR(16) NOT NULL,  -- basic / medium / hard
    content         TEXT NOT NULL,         -- 题干（Markdown / LaTeX）
    answer          JSONB,                 -- {"correct": "B", "steps": [...], "explanation": "..."}
    options         JSONB,                 -- 选择题选项 [{"key":"A","text":"..."}]
    score           INTEGER DEFAULT 0,
    source          VARCHAR(32) DEFAULT 'manual',  -- manual / llm_generated / imported
    usage_count     INTEGER DEFAULT 0,
    last_used_at    TIMESTAMPTZ,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_questions_kp ON questions(knowledge_point_id);
CREATE INDEX idx_questions_type_diff ON questions(question_type, difficulty);
```

### 7.2 papers（试卷表）

```sql
CREATE TABLE papers (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title           VARCHAR(256) NOT NULL,
    subject         VARCHAR(64) NOT NULL DEFAULT 'math',
    grade           VARCHAR(32),
    exam_type       VARCHAR(32),              -- NULL=通用 / gaokao / zhongkao
    total_score     INTEGER NOT NULL,
    time_limit_minutes INTEGER,
    content_json    JSONB NOT NULL,           -- 试卷结构化数据（学生版快照）
    answer_json     JSONB,                   -- 参考答案与解析（教师版）
    markdown        TEXT,                     -- 可打印 Markdown
    oss_key_json    VARCHAR(512),
    oss_key_md      VARCHAR(512),
    question_ids    UUID[] NOT NULL,          -- 关联题目 ID 列表
    knowledge_coverage JSONB,                -- 知识点覆盖统计
    difficulty_distribution JSONB,           -- 实际难度分布
    status          VARCHAR(16) DEFAULT 'preview',  -- preview / saved / archived
    created_by      VARCHAR(64),             -- user_id
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);
```

### 7.3 exam_templates（考试模板表）

```sql
CREATE TABLE exam_templates (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    exam_type       VARCHAR(32) NOT NULL,     -- gaokao / zhongkao
    variant         VARCHAR(32) NOT NULL DEFAULT 'default',  -- new_gaokao / national_i / ...
    grade           VARCHAR(32),
    subject         VARCHAR(64) NOT NULL DEFAULT 'math',
    template_json   JSONB NOT NULL,           -- 题型结构、分值、难度分布
    knowledge_points JSONB NOT NULL,          -- 考纲知识点 ID 列表
    is_active       BOOLEAN DEFAULT true,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);
```

### 7.4 content_assets（升级）

试卷的 JSON 和 Markdown 作为 `kind = 'paper'` 的行在用户确认保存后写入，关联 `papers.id`。

---

## 8. ToolGuard / 安全设计

### 8.1 敏感操作

| Tool | 敏感原因 | 授权方式 |
| --- | --- | --- |
| `save_paper` | 写 DB + OSS，数据持久化 | ToolGuard 拦截，用户确认后执行 |
| `query_question_bank` | 只读 | 无需授权 |

### 8.2 生成内容标记

LLM 生成的题目（`source: "llm_generated"`）在试卷 Markdown 中用 `[AI生成]` 标记，预览时用户可逐题替换或删除。

---

## 9. 错误处理与降级

| 场景 | 处理策略 |
| --- | --- |
| 需求参数缺失 | `parse_paper_requirements` 返回 `complete: false` + `clarification_questions`，Skill 中断并返回反问 |
| LLM 不可用 | `parse_paper_requirements` 退回规则解析；`generate_questions` 返回空 gaps；`generate_answers` 返回仅含正确答案无解析 |
| 题库中某知识点无候选 | `select_questions` 产生缺口 → `generate_questions` LLM 补题 |
| 模板未找到 | `get_exam_template` 返回 error，Skill 降级为通用 `paper_generation` |
| OSS 写入失败 | `save_paper` 返回 failure，前端提示用户稍后重试 |
| 用户拒绝试卷 | 不生成本地数据，`paper_id` 对应的预览数据在内存中过期 |

---

## 10. 实施计划

| 阶段 | 内容 | 涉及文件 |
| --- | --- | --- |
| Phase 1 | `QueryService` 扩展：注入 `user_profile_id` 和 `user_info` 到 context | `app/services/query_service.py` |
| Phase 2 | 新增 `questions` / `papers` / `exam_templates` 迁移 + Repository | `script/db/migration/`, `app/db/repositories/` |
| Phase 3 | 实现 8 个 Tool | `app/tools/paper_tools.py` |
| Phase 4 | 重写 `PaperGenerationSkill` + 新增 `GaokaoPaperGenerationSkill`、`ZhongkaoPaperGenerationSkill` | `app/skills/paper_generation.py`, `app/skills/gaokao_paper_generation.py`, `app/skills/zhongkao_paper_generation.py` |
| Phase 5 | 扩展 `MathAgent` 路由（exam_type 分支 + save_paper 分支） | `app/agents/math_agent.py` |
| Phase 6 | 扩展 `SmallModelIntentClient` 识别"高考"/"中考"/"保存试卷" | `app/intent/small_model_client.py` |
| Phase 7 | 更新 `SkillRegistry` + `ToolRegistry` | `app/skills/registry.py`, `app/tools/registry.py` |
| Phase 8 | 集成测试 | `tests/test_paper_generation_skill.py`, `tests/test_gaokao_skill.py` |

---

## 附录 A：parse_paper_requirements System Prompt 模板

```
你是智能教学平台的组卷需求分析助手。
根据用户描述和用户画像信息，提取组卷参数。

已知用户信息：
- 年级：{grade}
- 薄弱知识点：{subject_weaknesses}
- 最近学习知识点：{recent_knowledge_points}

输出 JSON 格式：
{
  "complete": true/false,
  "partial_spec": {
    "title": "试卷标题",
    "subject": "math",
    "grade": "...",
    "knowledge_points": ["知识点1", "知识点2"],
    "question_types": [
      {"type": "choice", "count": N, "score_per": S},
      {"type": "fill_blank", "count": N, "score_per": S},
      {"type": "short_answer", "count": N, "score_per": S},
      {"type": "proof", "count": N, "score_per": S}
    ],
    "difficulty_distribution": {"basic": 0.5, "medium": 0.3, "hard": 0.2},
    "total_score": 150,
    "time_limit_minutes": 120
  },
  "clarification_questions": [
    {
      "question": "请问您希望覆盖哪些知识点？",
      "field": "knowledge_points",
      "type": "multi_select",
      "options": ["函数", "几何", "数列", ...]
    }
  ]
}

规则：
1. 用户已明确的字段直接填入 partial_spec，complete 为 true
2. 知识点、难度、题量任一关键字段缺失时 complete=false，生成澄清问题
3. 用户画像中的年级和薄弱知识点可作为默认值补全
4. clarification_questions 中每个问题的 options 不超过 8 个
```

## 附录 B：generate_questions System Prompt 模板

```
你是数学题目生成助手。根据指定的知识点、题型和难度生成题目。

要求：
1. 题干使用 LaTeX 数学公式（$$...$$ 或 $...$）
2. 选择题提供 4 个选项，其中恰好 1 个正确
3. 填空题答案明确且唯一
4. 解答题和证明题有明确的解答/证明目标
5. 难度严格遵循指定级别

输出 JSON 格式：
{
  "content": "题目正文（支持 LaTeX）",
  "question_type": "choice|fill_blank|short_answer|proof",
  "difficulty": "basic|medium|hard",
  "knowledge_point": "知识点名称",
  "options": [{"key": "A", "text": "..."}, ...],
  "correct_answer": "正确答案"
}
```

## 附录 C：generate_answers System Prompt 模板

```
你是数学答案解析助手。为给定题目生成详细的参考答案和解析。

输出 JSON 格式：
{
  "correct_answer": "正确答案",
  "steps": [
    {"step": 1, "description": "第一步做什么", "formula": "相关公式"}
  ],
  "key_formulas": ["公式1", "公式2"],
  "common_mistakes": ["常见错误1", "常见错误2"],
  "scoring_points": [{"point": "得分点描述", "score": 分值}]
}
```

## 附录 D：高考 / 中考模板配置示例

模板存储在 `config/exam_templates/` 或 `exam_templates` 表中：

- `gaokao_new_gaokao.yaml` — 新高考 I 卷
- `gaokao_national_i.yaml` — 全国 I 卷
- `zhongkao_default.yaml` — 中考通用（满分 120/150 按省份参数化）

```yaml
# gaokao_new_gaokao.yaml
exam_type: gaokao
variant: new_gaokao
total_score: 150
time_limit_minutes: 120
sections:
  - name: 单项选择题
    type: choice
    count: 8
    score_per: 5
    difficulty: [basic, medium]
  - name: 多项选择题
    type: multi_choice
    count: 3
    score_per: 6
    difficulty: [medium]
  - name: 填空题
    type: fill_blank
    count: 3
    score_per: 5
    difficulty: [medium, hard]
  - name: 解答题
    type: short_answer
    count: 5
    score_per: [13, 15, 15, 17, 17]
    difficulty: [medium, hard, hard, hard, hard]
knowledge_points:
  - kp_func
  - kp_geometry
  - kp_probability
  - kp_sequence
  - kp_trigonometry
  - kp_vector
  - kp_derivative
  - kp_conic
  - kp_solid_geometry
difficulty_distribution:
  basic: 0.3
  medium: 0.4
  hard: 0.3
```

## 附录 E：知识图谱搜索 Skill（待选）

文档 `单Agent调用不同Skill完成任务验证.md` 中已验证 MathAgent 调度多种 Skill 的模式。当 `paper_generation` Skill 内的 `query_question_bank` 需要从题库中查询知识点时，可以借助 `math_knowledge_websearch` Skill 的知识点检索链路，通过 `web_search` Tool 补充候选题目，作为题库不足时的补充数据源。
