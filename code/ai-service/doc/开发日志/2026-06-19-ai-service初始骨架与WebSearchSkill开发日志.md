# 2026-06-19 AI Service 初始骨架与 WebSearch Skill 开发日志

## 今日目标

围绕 `ai-service` 完成初始项目骨架、数据库初始化脚本、环境配置集中化，以及数学知识点 WebSearch Skill 的开发与本地测试验证。

## 架构与文档整理

今天先在 `doc` 目录下补充和调整了 AI Service 的设计文档体系，主要包括：

- 新建并持续完善 `架构设计文档.md`，明确 FastAPI、MCP、Agent、Skill、Tool、数据库连接层和敏感操作授权层的职责边界。
- 在架构图引用上切换到同目录下的 `03_架构设计图.png`，让文档图示和当前设计保持一致。
- 新建 `数据库字段和数据格式规范.md`，整理 query、answer、intent、tool result、业务过程日志、操作日志、测试日志、OSS 内容索引等数据格式。
- 补充数据库索引设计、外键约束策略、三天默认日志保留周期、日志归档建议、敏感字段脱敏规则，以及 Flyway 迁移工具约定。
- 新建 `初始代码骨架设计.md`，作为后续代码目录和模块职责的落地依据。
- 新建 `环境配置文档.md`，集中说明 `.env` 中所有配置项的用途和填写方式。

## 数据库初始化

在 `smart_learn/script/db` 下完成数据库创建与初始化脚本准备，形成基础迁移能力：

- 新建 `migration/V1__init_ai_service_schema.sql`，初始化 AI Service 主要表结构。
- 新建 `migration/V2__seed_ai_service_reference_data.sql`，用于种子数据和参考数据初始化。
- 新建 `run-migrations.py` 和 `run-migrations.ps1`，支持本地执行数据库迁移。
- 数据库侧已围绕以下核心表建模：
  - `queries`
  - `answers`
  - `answer_chunks`
  - `prompt_extractions`
  - `intent_logs`
  - `agent_runs`
  - `skill_calls`
  - `tool_calls`
  - `sensitive_approvals`
  - `business_process_logs`
  - `operation_logs`
  - `module_io_test_logs`
  - `content_assets`
  - `log_archives`

数据库设计上保留了“正文内容存 OSS，数据库保存索引和元数据”的原则，适配视频、文案、教学资料等内容资产。

## 项目代码骨架

在 `app` 下完成 FastAPI 项目骨架初始化，当前模块分层如下：

- `api`：接口层，包含健康检查、聊天入口、审批入口和 MCP 入口。
- `schemas`：请求、响应、意图识别、ToolResult、审批等数据结构。
- `db`：数据库连接层和 repository，不让 API 层直接操作数据库。
- `intent`：提示词摘取、小模型意图识别、Agent 路由。
- `agents`：不同业务 Agent 的编排入口。
- `skills`：业务能力层，负责组合多个 Tool 完成具体任务。
- `tools`：底层工具层，统一返回 `ToolResult`。
- `guard`：敏感操作识别、授权等待、执行状态控制。
- `logging`：业务过程日志和操作日志写入。
- `services`：查询服务、流式回答服务、LLM 服务、OSS 服务、归档服务。
- `workers`：异步任务和日志归档 worker 占位。

这个骨架基本对应当前架构设计：用户请求进入 API 后，由意图识别决定目标 Agent；Agent 调用 Skill；Skill 调用 Tool；过程中通过日志模块记录关键步骤。

## WebSearch Tool 开发

新增 `app/tools/web_search_tools.py`，实现基于 Tavily API 的 `web_search` Tool。

关键设计：

- API Key 不写入源码，通过 `AI_SERVICE_TAVILY_API_KEY` 从环境变量读取。
- Tool 只负责搜索动作，不负责决定业务流程。
- 输入参数支持：
  - `query`
  - `max_results`
  - `search_depth`
  - `include_answer`
  - `include_raw_content`
- 输出统一包装为 `ToolResult`，包含：
  - `query`
  - `answer`
  - `results`
  - `metadata.data_source = tavily`
  - `metadata.result_count`
- 对缺少 Key、参数为空、请求超时、请求失败分别返回标准错误结构。

同时在 `app/tools/registry.py` 注册 `web_search`，让 Skill 可以通过 `get_tool("web_search")` 调用。

## 数学知识点 WebSearch Skill 开发

新增 `app/skills/math_knowledge_websearch.py`，实现 `MathKnowledgeWebSearchSkill`。

目标是：用户搜索某个数学知识点时，返回结构化 Markdown 学习文档。

当前流程：

1. 从上下文中提取知识点，优先读取 `context.knowledge_point`，否则使用 `query_text`。
2. 调用 `web_search` 搜索知识点概念、定义和讲解。
3. 调用 `web_search` 搜索 Bilibili 相关知识点讲解视频。
4. 调用 `web_search` 搜索相关例题、练习题和答案解析。
5. 将搜索结果组装为 Markdown 草稿。
6. 调用 `generate_document` Tool 对文档草稿进行生成或润色。
7. 将本次 Skill 的输入输出写入 `business_process_logs`。

生成的 Markdown 当前包含以下章节：

- 简短标题
- 概念
- 讲解
- 视频推荐
- 题目
- 配图建议

其中“配图建议”先以文本建议方式保留，后续可以接入图片搜索 Tool 或本地题库图片资源，再上传 OSS 并回填图片链接。

## Knowledge Search Agent 接入

新增 `app/agents/knowledge_search_agent.py`，用于承接知识点搜索类意图。

接入点：

- 在 `app/agents/registry.py` 注册 `KnowledgeSearchAgent`。
- 在 `app/skills/registry.py` 注册 `MathKnowledgeWebSearchSkill`。
- 在 `app/intent/small_model_client.py` 中加入知识点搜索类路由：
  - 用户提示词包含“知识点”
  - 或包含“讲解”
  - 或包含“搜索”
  - 或包含“查找”
  - 或包含 `knowledge`

命中后返回：

- `intent_type = knowledge_search`
- `target_agent = knowledge_search_agent`
- `fallback_agent = general_learning_agent`

## LLM 与文档生成 Tool

新增或完善 `app/services/llm_service.py` 和 `app/tools/generation_tools.py`。

关键点：

- `LlmService` 封装 OpenAI-compatible Chat Completions 风格接口。
- 模型名默认使用 `deepseeek-ve-pro`。
- `AI_SERVICE_LLM_API_KEY` 和 `AI_SERVICE_LLM_BASE_URL` 同时存在时才启用真实模型调用。
- 未配置完整 LLM 时，`generate_document` 返回占位内容，保证本地开发可以先跑通 Agent、Skill、Tool 链路。
- 单元测试中通过 mock 隔离真实 `.env`，避免本地配置了 LLM 后测试变成外部集成测试。

## 环境配置集中化

新增以下文件：

- `.env`
- `.env.example`
- `.gitignore`
- `doc/环境配置文档.md`

配置项集中到 `.env`，包括：

- `AI_SERVICE_DATABASE_URL`
- `AI_SERVICE_TAVILY_API_KEY`
- `AI_SERVICE_TAVILY_SEARCH_URL`
- `AI_SERVICE_LLM_API_KEY`
- `AI_SERVICE_LLM_MODEL`
- `AI_SERVICE_LLM_BASE_URL`
- `AI_SERVICE_LLM_TIMEOUT_SECONDS`
- `AI_SERVICE_OSS_BUCKET`
- `AI_SERVICE_OSS_ENDPOINT`
- `AI_SERVICE_APPROVAL_TIMEOUT_SECONDS`
- `AI_SERVICE_LOG_RETENTION_DAYS`
- `AI_SERVICE_INTENT_MODEL_NAME`

同时将 `app/config.py` 中原本可能包含真实数据库密码的默认值替换为不含真实密码的占位值，真实配置只保留在本地 `.env`。

## 测试与验证

当前新增测试包括：

- `tests/test_intent_router.py`
- `tests/test_llm_generation_tool.py`
- `tests/test_math_knowledge_websearch_skill.py`
- `tests/test_tool_result.py`
- `tests/test_web_search_tool.py`

今天验证过的命令：

```powershell
cd F:\smart_learn\smart_learn\code\ai-service
python -m pytest -q
```

当前结果：

```text
5 passed
```

还验证过：

```powershell
python -m compileall app tests worker.py
```

语法编译通过。

注意：如果在 `F:\smart_learn` 根目录直接运行 pytest，会因为找不到 `app` 包报错。测试应在 `F:\smart_learn\smart_learn\code\ai-service` 下执行，或者额外配置 `PYTHONPATH`。

## 本地运行说明

本地测试：

```powershell
cd F:\smart_learn\smart_learn\code\ai-service
.\.venv\Scripts\Activate.ps1
python -m pytest -q
```

如果不想看到 `.pytest_cache` 权限警告，可以执行：

```powershell
python -m pytest -q -p no:cacheprovider
```

本地启动：

```powershell
python -m uvicorn app.main:app --host 127.0.0.1 --port 8001 --reload
```

启动后访问：

- `http://127.0.0.1:8001/health`
- `http://127.0.0.1:8001/docs`

直接测试数学知识点 Skill：

```powershell
python -c "from app.skills.math_knowledge_websearch import MathKnowledgeWebSearchSkill; r=MathKnowledgeWebSearchSkill().execute({'request_id':'local-test-001','query_text':'一元二次方程'}); print(r['markdown'])"
```

## 重要设计决策

- API 层不直接访问数据库，数据库操作统一通过连接层和 Repository。
- Agent 只负责调度业务 Skill，不直接写复杂底层工具逻辑。
- Skill 可以组合多个 Tool 完成一个业务目标。
- Tool 统一返回 `ToolResult`，便于日志、错误处理和后续 MCP 封装。
- 敏感操作在 Tool 执行前进入 `ToolGuard`，后续可扩展为 API 发起授权、状态停滞、授权后继续执行、超时或取消后退出。
- 外部密钥和真实密码不写入源码，统一放 `.env`。
- 单元测试不依赖真实 Tavily、真实 LLM 或真实数据库，真实调用后续单独作为集成测试处理。

## 后续待办

- 为数学知识点搜索增加图片搜索或题库图片资源接入能力。
- 将 Skill 执行过程中的三次搜索结果分别写入 `tool_calls`。
- 增加真实 WebSearch 集成测试，但默认跳过，只有配置 Key 时手动运行。
- 完善 `skill_calls` 表写入，目前重点先写业务过程日志。
- 增加 API 级别的知识点搜索测试入口，方便从 `/docs` 直接调试。
- 为 LLM 真实调用补充失败降级策略，避免外部模型接口失败时整个业务链路中断。
