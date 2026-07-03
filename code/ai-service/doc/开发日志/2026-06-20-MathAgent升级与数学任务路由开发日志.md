# 2026-06-20 MathAgent 升级与数学任务路由开发日志

## 今日目标

将原有只负责知识点搜索的 `KnowledgeSearchAgent` 升级为面向数学教学与学习场景的 `MathAgent`，让数学领域请求统一进入数学 Agent，再由 Agent 根据具体意图调度对应 Skill。

## 主要改动

### 1. KnowledgeSearchAgent 升级为 MathAgent

删除原文件：

```text
app/agents/knowledge_search_agent.py
```

新增文件：

```text
app/agents/math_agent.py
```

Agent 类名由 `KnowledgeSearchAgent` 修改为 `MathAgent`，注册名称由 `knowledge_search_agent` 修改为：

```text
math_agent
```

升级后，MathAgent 不再局限于知识点搜索，而是作为数学领域的统一任务调度层，负责承接：

- 数学知识点学习
- 数学概念讲解
- 数学习题与解题需求
- 数学教案生成
- 数学试卷与组卷任务
- 后续可能增加的学情分析、错题分析等数学任务

### 2. MathAgent Skill 调度规则

`MathAgent.run()` 从上下文中的 `intent.intent_type` 获取数学任务类型，再选择具体 Skill。

当前调度关系如下：

| 意图类型 | 调用 Skill | 用途 |
| --- | --- | --- |
| `math_lesson_plan_generation` | `lesson_plan_generation` | 生成数学教案 |
| `math_paper_generation` | `paper_generation` | 生成数学试卷或组卷 |
| `math_knowledge_learning` | `math_knowledge_websearch` | 搜索数学知识点并生成结构化学习文档 |
| 其他暂未细分的数学意图 | `math_knowledge_websearch` | 当前作为数学学习任务的默认处理 Skill |

核心调度代码：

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

这个设计保留了 Agent 和 Skill 的职责边界：

- MathAgent 负责理解数学任务并选择业务能力。
- Skill 负责组织具体业务流程。
- Tool 负责执行搜索、生成文档等底层动作。

### 3. Agent 注册表调整

修改文件：

```text
app/agents/registry.py
```

主要改动：

- 移除 `KnowledgeSearchAgent` 的导入和注册。
- 导入并注册 `MathAgent`。
- `get_agent("math_agent")` 现在可以返回 MathAgent 实例。

### 4. 数学意图识别扩展

修改文件：

```text
app/intent/small_model_client.py
```

当前小模型客户端仍使用关键词规则模拟真实意图识别模型。今天增加了数学领域识别逻辑，识别到数学请求后优先路由到 `math_agent`。

当前数学领域关键词包括：

- 数学
- 算术
- 方程
- 不等式
- 函数
- 几何
- 代数
- 数列
- 集合
- 概率
- 统计
- 微积分
- 导数
- 极限
- 矩阵
- 向量
- 三角函数
- `math`

数学任务分类规则：

1. 包含“组卷”“试卷”或 `paper`，识别为 `math_paper_generation`。
2. 包含“教案”或 `lesson`，识别为 `math_lesson_plan_generation`。
3. 其他数学教学和学习请求，识别为 `math_knowledge_learning`。
4. 上述数学意图的目标 Agent 均为 `math_agent`。
5. 低置信度或异常情况继续使用 `general_learning_agent` 作为兜底。

### 5. 防止非数学请求误路由

初步实现时曾考虑把“知识点”作为数学关键词，但“语文知识点”“英语知识点”也会包含该词，会导致非数学请求错误进入 MathAgent。

因此最终将“知识点”“公式”“解题”等可能跨学科出现的通用词移出数学领域关键词，只保留能明确表达数学领域的词。

当前路由结果示例：

| 用户请求 | 识别意图 | 目标 Agent |
| --- | --- | --- |
| 请生成一份数学教案 | `math_lesson_plan_generation` | `math_agent` |
| 生成一份函数测试卷 | `math_paper_generation` | `math_agent` |
| 讲解一元二次方程知识点 | `math_knowledge_learning` | `math_agent` |
| 请生成一份语文教案 | `lesson_plan_generation` | `lesson_plan_agent` |
| 讲解语文文言文知识点 | `unknown` | `general_learning_agent` |

## 测试改动

新增文件：

```text
tests/test_math_agent.py
```

该测试通过 mock Skill 注册入口，验证 `math_knowledge_learning` 意图确实会调用 `math_knowledge_websearch`。

修改文件：

```text
tests/test_intent_router.py
```

新增或调整的测试场景：

- 数学教案路由到 `math_agent`。
- 非数学教案仍路由到 `lesson_plan_agent`。
- 数学知识点请求路由到 `math_agent`。
- 非数学知识点请求不会误路由到 `math_agent`。

## 验证结果

执行命令：

```powershell
cd F:\smart_learn\smart_learn\code\ai-service
.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider
```

测试结果：

```text
9 passed
```

同时执行 Python 语法编译检查：

```powershell
.\.venv\Scripts\python.exe -m compileall app tests worker.py
```

相关模块编译通过。

## 当前数学任务链路

```text
用户数学请求
    -> API / MCP
    -> 提示词摘取
    -> 小模型数学意图识别
    -> math_agent
        -> 数学教案：lesson_plan_generation
        -> 数学组卷：paper_generation
        -> 数学学习：math_knowledge_websearch
            -> web_search Tool
            -> generate_document Tool
            -> 业务过程日志落库
```

## 重要设计决策

- 使用领域 Agent 聚合数学业务能力，避免为每一种数学操作新增独立 Agent。
- MathAgent 只负责任务调度，不直接调用 Tavily、LLM 或数据库。
- MathAgent 通过 Skill 注册表获取 Skill，保持组件之间的低耦合。
- 非数学任务继续交给原有通用 Agent、教案 Agent 或组卷 Agent。
- 数学关键词规则只是初始实现，后续替换为真实小模型时保持 `IntentRecognitionResult` 数据结构不变。

## 后续待办

- 为 MathAgent 增加独立的数学题目解析 Skill。
- 为 MathAgent 增加错题归因和学情分析 Skill。
- 将数学学段、年级、教材版本、知识点名称抽取为结构化字段。
- 优化数学任务路由，支持一个请求拆分成知识检索、教案生成和题目生成等多个步骤。
- 增加 MathAgent API 集成测试，覆盖数据库落库和业务日志记录。
- 为真实小模型意图识别准备数学意图标签和测试样本集。

---

## MCP 接入实施记录

### 实施范围

根据 `doc/Awesome MCP Servers接入实施方案.md`，今天完成了 MCP 接入的第一阶段，并用 Filesystem MCP 做了真实调用。Awesome MCP Servers 只作为人工选型目录，系统不会让 Agent 自动下载或执行目录中的任意项目。

本次实现覆盖：

- MCP Server YAML 配置和白名单
- Python MCP 客户端
- 同步 Tool 链与异步 MCP SDK 之间的运行桥接
- MCP Tool 到本地 `BaseTool` 的适配
- 动态 Tool 注册
- FastAPI 启动与关闭处理
- Filesystem MCP 只读试点
- 单元测试和真实进程集成测试

Playwright MCP、PostgreSQL MCP 和 Tavily MCP 尚未启用。

### 依赖调整

修改文件：

```text
requirements.txt
```

新增依赖：

```text
mcp>=1.0,<2
PyYAML>=6,<7
```

本地安装到 `.venv` 的 MCP Python SDK 版本为：

```text
mcp 1.28.0
```

MCP SDK 使用异步会话；项目现有 `BaseTool.run()`、`Skill.execute()` 和 `Agent.run()` 仍为同步接口。为减少一次性改动，本轮没有重写整个调用链，而是增加后台事件循环，把同步 Tool 调用转交给异步 MCP Client。

### 新增 MCP 集成目录

新增目录：

```text
app/integrations/mcp/
```

文件及职责如下：

| 文件 | 职责 |
| --- | --- |
| `models.py` | 定义 Server 配置、Tool 描述、风险等级和运行状态 |
| `config_loader.py` | 使用 `yaml.safe_load` 读取并校验本地白名单配置 |
| `exceptions.py` | 定义配置、连接、超时、Tool 禁用等错误类型 |
| `async_runtime.py` | 在后台线程运行长期事件循环，为同步 Tool 提供异步调用入口 |
| `client.py` | 建立 stdio 或 Streamable HTTP 会话，执行初始化、`list_tools` 和 `call_tool` |
| `client_manager.py` | 管理 Server 配置、Tool 发现结果、连接状态和同步调用桥接 |
| `result_mapper.py` | 将 MCP SDK 返回对象转换为受控、可序列化的数据 |
| `bootstrap.py` | 在 FastAPI 启动时发现 Tool，在关闭时清理注册表和运行器 |
| `__init__.py` | 暴露 MCP Client Manager 入口 |

### MCP 配置模型

`McpServerConfig` 当前支持两种传输：

```text
stdio
streamable_http
```

每个 Server 需要配置名称、开关、启动命令或 URL、允许 Tool、禁止 Tool、风险等级、调用超时和响应大小上限。

配置加载阶段会检查：

- stdio Server 是否有启动命令
- Streamable HTTP Server 是否使用 HTTPS
- 共享配置是否错误指向 localhost 或回环地址
- 同一个 Tool 是否同时存在于允许和禁止列表
- Server 名称是否重复

配置文件不存在时按“没有启用任何 MCP Server”处理，FastAPI 仍能正常启动。

### 子进程环境变量处理

stdio MCP Server 不会获得当前 Python 进程的全部环境变量。`client.py` 只传递 Windows 运行所需变量，以及 Server 配置 `env_names` 明确列出的变量。

当前保留的基础变量包括：

```text
PATH
SystemRoot
ComSpec
TEMP
TMP
USERPROFILE
APPDATA
LOCALAPPDATA
```

如果 PostgreSQL MCP 后续需要 DSN，配置中只写环境变量名称：

```yaml
env_names:
  - AI_SERVICE_MCP_POSTGRES_DSN
```

客户端会从系统环境和项目 `.env` 中读取该变量，但不会把其他 LLM、Tavily 或数据库 Secret 一并交给第三方 Server。

### 后台异步运行器

新增 `AsyncRuntime`，它在守护线程中创建独立事件循环。同步 Tool 调用通过 `asyncio.run_coroutine_threadsafe()` 提交 MCP 协程，并等待结果。

选择这种方式是因为 FastAPI 已经运行事件循环，不能在请求处理中直接调用 `asyncio.run()`。后续把 Agent、Skill、ToolGuard 全部改为异步后，可以删除该兼容层，让 MCP Adapter 原生 `await` Client。

超时后，运行器会取消 Future，并返回 `MCP_CALL_TIMEOUT`，而不是让请求无限等待。

### MCP Client

`McpClient` 使用官方 SDK 提供的：

```python
ClientSession
StdioServerParameters
stdio_client
streamable_http_client
```

单次调用流程：

```text
建立传输
-> 创建 ClientSession
-> initialize
-> list_tools 或 call_tool
-> 关闭 Session
-> 关闭传输
```

当前每次调用使用短会话，便于先验证协议和失败隔离。连接复用、保活和重连冷却留到后续阶段。

### MCP Tool 结果转换

`result_mapper.py` 读取 MCP 的 `content`、`structuredContent` 和 `isError`，转换为项目内部数据。

处理规则：

- 文本和结构化内容进入 `ToolResult.data`
- MCP `isError=true` 转换为失败结果
- 响应超过 `max_response_bytes` 时只保留预览并设置 `response_truncated=true`
- SDK 和协议对象不会直接放入 Agent 上下文

当前新增的错误码包括：

```text
MCP_CONFIGURATION_ERROR
MCP_SERVER_UNAVAILABLE
MCP_TOOL_NOT_ALLOWED
MCP_TOOL_NOT_FOUND
MCP_CALL_TIMEOUT
MCP_RESPONSE_TOO_LARGE
MCP_ARGUMENT_INVALID
MCP_PROTOCOL_ERROR
```

### MCP Tool Adapter

新增文件：

```text
app/tools/mcp_tool_adapter.py
```

`McpToolAdapter` 将外部 MCP Tool 包装为本地 `BaseTool`。调用前使用第三方 Tool 的 JSON Schema 校验参数，调用后统一返回 `ToolResult`。

Tool 元数据包含：

```json
{
  "source": "mcp",
  "server_name": "filesystem",
  "external_tool_name": "read_text_file",
  "risk_level": "read_only",
  "is_sensitive": false,
  "response_truncated": false
}
```

这样 Agent 和 Skill 不需要识别 MCP SDK 类型，也不用关心 Server 的启动命令。

### Tool Registry 改造

修改文件：

```text
app/tools/registry.py
```

原注册表只有模块加载时创建的静态字典。本轮新增：

```python
register_tool(tool, replace=False)
unregister_tools_by_prefix(prefix)
list_tool_names()
```

读写操作通过 `RLock` 保护。外部 Tool 使用下列名称格式：

```text
mcp.{server_name}.{external_tool_name}
```

例如：

```text
mcp.filesystem.read_text_file
mcp.filesystem.list_directory
```

默认不允许覆盖同名本地 Tool。

### MCP 风险等级与 ToolGuard

新增文件：

```text
app/guard/mcp_policy.py
```

风险等级分为：

```text
read_only
external_network
write_limited
sensitive_write
process_control
```

`write_limited`、`sensitive_write` 和 `process_control` 会让 Adapter 标记 `is_sensitive=true`，现有 `ToolGuard` 随后返回 `pending_approval`。没有配置风险等级的第三方 Tool 默认按 `sensitive_write` 处理。

### FastAPI 生命周期和状态接口

修改文件：

```text
app/main.py
app/api/routes_mcp.py
```

FastAPI 启动时执行：

```text
读取 MCP 配置
-> 连接已启用 Server
-> list_tools
-> 白名单过滤
-> 创建 McpToolAdapter
-> 注册到 Tool Registry
```

服务关闭时移除 `mcp.` 前缀 Tool，并停止后台事件循环。

新增只读接口：

```text
GET /mcp/servers
GET /mcp/tools
```

`/mcp/servers` 返回启用状态、传输方式、连接状态、Tool 数量和脱敏后的错误；`/mcp/tools` 返回已经通过白名单的 Tool 名称、描述和风险等级。

### 环境配置改动

修改文件：

```text
.env
.env.example
app/config.py
doc/环境配置文档.md
```

新增配置：

```env
AI_SERVICE_MCP_ENABLED=false
AI_SERVICE_MCP_CONFIG_PATH=config/mcp_servers.local.yaml
AI_SERVICE_MCP_CONNECT_TIMEOUT_SECONDS=10
AI_SERVICE_MCP_CALL_TIMEOUT_SECONDS=30
AI_SERVICE_MCP_MAX_RESPONSE_BYTES=2097152
AI_SERVICE_MCP_POSTGRES_DSN=
AI_SERVICE_RUN_MCP_INTEGRATION_TESTS=false
```

MCP 总开关默认关闭。关闭时，FastAPI 不会启动第三方进程。

Pydantic Settings 增加 `extra="ignore"`，避免测试控制变量等 `.env` 字段造成应用启动失败。集成测试开关也已经作为正式字段加入 Settings。

### Filesystem MCP 试点

新增配置：

```text
config/mcp_servers.example.yaml
config/mcp_servers.local.yaml
```

Filesystem MCP 固定版本：

```text
@modelcontextprotocol/server-filesystem@2026.1.14
```

允许目录：

```text
F:/smart_learn/smart_learn/code/ai-service/doc
```

当前只开放：

```text
read_text_file
list_directory
search_files
get_file_info
list_allowed_directories
```

写文件、编辑文件、创建目录和移动文件均在禁止列表中。

Windows PowerShell 会优先解析 `npx.ps1`，本机执行策略会阻止它，因此配置使用 `npx.cmd`。npm 默认缓存目录也存在权限问题，现已将缓存固定到：

```text
ai-service/.npm-cache
```

`.npm-cache` 和 `config/mcp_servers.local.yaml` 已加入 `.gitignore`。

### 测试目录调整

MCP 测试最初放在 `tests/mcp`，这个目录名会遮住官方 Python 包 `mcp`，导致：

```text
ImportError: cannot import name 'ClientSession' from 'mcp'
```

测试目录最终改为：

```text
tests/mcp_integration
```

新增测试文件：

| 文件 | 测试内容 |
| --- | --- |
| `test_config_loader.py` | YAML 解析、权限列表和重复 Server 检查 |
| `test_result_mapper.py` | MCP 内容转换与大响应截断 |
| `test_mcp_tool_adapter.py` | ToolResult、参数校验和敏感标记 |
| `test_tool_registry.py` | 动态注册与移除 |
| `test_filesystem_integration.py` | 启动真实 Filesystem MCP 并读取允许目录中的文档 |

普通测试默认跳过真实进程测试：

```text
17 passed, 1 skipped
```

打开集成测试开关后的结果：

```text
1 passed
```

### 真实调用结果

真实发现阶段成功注册了 5 个 Tool：

```text
mcp.filesystem.read_text_file
mcp.filesystem.list_directory
mcp.filesystem.search_files
mcp.filesystem.get_file_info
mcp.filesystem.list_allowed_directories
```

随后通过以下链路读取文档：

```text
ToolGuard
-> McpToolAdapter
-> McpClientManager
-> Filesystem MCP
-> ToolResult
```

读取文件：

```text
doc/单Agent调用不同Skill完成任务验证.md
```

返回结果：

```text
success=True
status=executed
tool=mcp.filesystem.read_text_file
risk_level=read_only
response_truncated=False
```

FastAPI 生命周期也完成验证。打开 MCP 总开关后，`/mcp/servers` 返回 Filesystem 已连接、Tool 数量为 5；`/mcp/tools` 返回上述 5 个本地名称。退出测试客户端后，后台运行器正常关闭。

### 遇到的问题与处理

本轮遇到四个实际问题：

1. PowerShell 禁止执行 `npx.ps1`，改用 `npx.cmd`。
2. npm 用户缓存目录无写权限，将缓存迁到项目 `.npm-cache`。
3. `tests/mcp` 遮住官方 SDK，测试目录改名为 `tests/mcp_integration`。
4. `.env` 新字段触发 Pydantic `extra_forbidden`，补充 Settings 字段并设置 `extra="ignore"`。

这些问题都已经通过重新测试确认修复。

### 当前限制与后续工作

- 当前 MCP Client 每次 Tool 调用都会建立短会话，尚未做连接复用。
- Agent、Skill 和 ToolGuard 仍是同步接口，后台事件循环属于兼容方案。
- PostgreSQL MCP 尚未创建只读数据库账号，也没有接入 SQL 策略检查。
- Playwright MCP 尚未确定固定版本、允许域名和下载限制。
- Filesystem MCP 启动时报告其依赖 `glob@10.5.0` 已弃用；当前调用正常，升级版本时需要重新执行契约测试和真实集成测试。
- `skill_calls`、MCP Server 状态表和 Tool Schema 快照表尚未落库。

下一轮优先处理全链路异步入口，或者先接 PostgreSQL MCP 只读查询。两项不应同时展开，先把其中一条链路跑稳。

---

## Tool 与 Skill 架构图

下图记录 2026-06-20 代码中的实际调用层次。Agent 负责选择 Skill；Skill 从 Tool Registry 取得 Tool，并交给 ToolGuard 判断是否需要用户授权。原生 Tool 和 MCP Tool 最终都返回统一的 `ToolResult`。

```mermaid
flowchart TB
    User["用户请求"] --> API["FastAPI API 层"]
    API --> Intent["提示词摘取与小模型意图识别"]
    Intent --> AgentRegistry["Agent Registry"]

    AgentRegistry --> MathAgent["MathAgent"]
    AgentRegistry --> LessonAgent["LessonPlanAgent"]
    AgentRegistry --> PaperAgent["PaperGenerationAgent"]
    AgentRegistry --> GeneralAgent["GeneralLearningAgent"]

    MathAgent --> SkillRegistry["Skill Registry"]
    LessonAgent --> SkillRegistry
    PaperAgent --> SkillRegistry
    GeneralAgent --> SkillRegistry

    SkillRegistry --> MathSkill["MathKnowledgeWebSearchSkill"]
    SkillRegistry --> LessonSkill["LessonPlanGenerationSkill"]
    SkillRegistry --> PaperSkill["PaperGenerationSkill"]

    MathSkill -->|"get_tool()"| ToolRegistry["Tool Registry"]
    LessonSkill -->|"get_tool()"| ToolRegistry
    PaperSkill -->|"get_tool()"| ToolRegistry

    MathSkill -->|"run_tool()"| Guard["ToolGuard"]
    LessonSkill -->|"run_tool()"| Guard
    PaperSkill -->|"run_tool()"| Guard

    Guard -->|"非敏感，直接执行"| Native["原生 Tool"]
    Guard -->|"MCP 只读或外部网络"| Adapter["McpToolAdapter"]
    Guard -->|"敏感操作"| Approval["ApprovalService<br/>pending_approval"]

    Native --> WebSearch["web_search<br/>Tavily API"]
    Native --> Generate["generate_document<br/>LLM Service"]
    Native --> Asset["get_content_asset<br/>当前为占位实现"]
    Native --> UserTool["update_user_profile<br/>敏感 Tool"]

    Adapter --> Manager["McpClientManager"]
    Manager --> Client["McpClient"]
    Client --> McpServer["Filesystem MCP Server"]

    WebSearch --> Result["ToolResult"]
    Generate --> Result
    Asset --> Result
    UserTool --> Result
    McpServer --> Adapter --> Result
```

## Skill 与 Tool 关系图

当前三个 Skill 的直接依赖如下。`get_content_asset`、`update_user_profile` 和 Filesystem MCP Tool 已注册，但还没有接入现有 Skill 的业务流程。

```mermaid
flowchart LR
    subgraph AgentLayer["Agent 层"]
        MA["MathAgent"]
        LA["LessonPlanAgent"]
        PA["PaperGenerationAgent"]
    end

    subgraph SkillLayer["Skill 层"]
        MKS["math_knowledge_websearch"]
        LPS["lesson_plan_generation"]
        PPS["paper_generation"]
    end

    subgraph GuardLayer["保护层"]
        TG["ToolGuard.run_tool()"]
        APS["ApprovalService"]
    end

    subgraph ToolLayer["Tool 层"]
        WS["web_search"]
        GD["generate_document"]
        CA["get_content_asset"]
        UP["update_user_profile"]
        MCP["mcp.filesystem.*"]
    end

    MA -->|"知识学习或默认数学任务"| MKS
    MA -->|"数学教案"| LPS
    MA -->|"数学组卷"| PPS
    LA --> LPS
    PA --> PPS

    MKS -->|"概念、视频、题目，共 3 次"| TG
    MKS -->|"Markdown 整理，共 1 次"| TG
    LPS -->|"教案生成，共 1 次"| TG
    PPS -->|"试卷生成，共 1 次"| TG

    TG --> WS
    TG --> GD
    TG -->|"敏感时暂停"| APS
    APS -. "授权恢复待实现" .-> UP

    MKS -. "过程日志" .-> Logger["ProcessLogger"]
    Logger --> LogRepo["LogRepository<br/>business_process_logs"]

    CA -. "尚无 Skill 调用" .-> MKS
    MCP -. "尚无 Skill 调用" .-> MKS
```

当前直接调用清单：

| Skill | Tool | 调用次数 | 作用 |
| --- | --- | ---: | --- |
| `math_knowledge_websearch` | `web_search` | 3 | 搜索概念、Bilibili 视频、题目与解析 |
| `math_knowledge_websearch` | `generate_document` | 1 | 生成或整理 Markdown 文档 |
| `lesson_plan_generation` | `generate_document` | 1 | 生成教案 |
| `paper_generation` | `generate_document` | 1 | 生成试卷 |

## Skill、Tool 代码模块依赖图

```mermaid
flowchart TB
    subgraph Skills["app/skills"]
        SkillBase["base.py<br/>BaseSkill"]
        SkillRegistryFile["registry.py"]
        MathSkillFile["math_knowledge_websearch.py"]
        LessonSkillFile["lesson_plan_generation.py"]
        PaperSkillFile["paper_generation.py"]
    end

    subgraph Tools["app/tools"]
        ToolBase["base.py<br/>BaseTool"]
        ToolRegistryFile["registry.py"]
        WebFile["web_search_tools.py"]
        GenerateFile["generation_tools.py"]
        AssetFile["content_asset_tools.py"]
        UserFile["user_tools.py"]
        AdapterFile["mcp_tool_adapter.py"]
    end

    subgraph Guard["app/guard"]
        ApprovalFile["approval_service.py<br/>ToolGuard"]
        SensitiveFile["sensitive_registry.py"]
        McpPolicyFile["mcp_policy.py"]
    end

    subgraph Services["服务与公共对象"]
        ToolSchema["schemas/tool.py<br/>ToolResult"]
        LlmService["services/llm_service.py"]
        ProcessLogger["logging/process_logger.py"]
        LogRepo["db/repositories/log_repo.py"]
        Settings["config.py"]
    end

    subgraph MCP["app/integrations/mcp"]
        Bootstrap["bootstrap.py"]
        Manager["client_manager.py"]
        Client["client.py"]
        Runtime["async_runtime.py"]
        Mapper["result_mapper.py"]
        McpModels["models.py"]
        ConfigLoader["config_loader.py"]
    end

    SkillRegistryFile --> SkillBase
    SkillRegistryFile --> MathSkillFile
    SkillRegistryFile --> LessonSkillFile
    SkillRegistryFile --> PaperSkillFile

    MathSkillFile --> ToolRegistryFile
    MathSkillFile --> ApprovalFile
    MathSkillFile --> ProcessLogger
    LessonSkillFile --> ToolRegistryFile
    LessonSkillFile --> ApprovalFile
    PaperSkillFile --> ToolRegistryFile
    PaperSkillFile --> ApprovalFile

    ToolRegistryFile --> ToolBase
    ToolRegistryFile --> WebFile
    ToolRegistryFile --> GenerateFile
    ToolRegistryFile --> AssetFile
    ToolRegistryFile --> UserFile
    ToolRegistryFile --> AdapterFile

    WebFile --> Settings
    WebFile --> ToolSchema
    GenerateFile --> LlmService
    GenerateFile --> ToolSchema
    LlmService --> Settings
    AssetFile --> ToolSchema
    UserFile --> ToolSchema

    ApprovalFile --> ToolBase
    ApprovalFile --> ToolSchema
    ApprovalFile --> SensitiveFile
    ProcessLogger --> LogRepo

    Bootstrap --> Manager
    Bootstrap --> AdapterFile
    Bootstrap --> ToolRegistryFile
    AdapterFile --> ToolBase
    AdapterFile --> ToolSchema
    AdapterFile --> McpPolicyFile
    AdapterFile --> Manager
    AdapterFile --> Mapper
    Manager --> Client
    Manager --> Runtime
    Manager --> ConfigLoader
    Manager --> McpModels
    Client --> McpModels
```

图中箭头表示 Python 模块的直接导入或运行时调用依赖。MCP Tool 经过 `McpToolAdapter` 后与原生 Tool 使用同一套 `BaseTool` 和 `ToolResult` 接口，因此 Skill 不需要理解 MCP SDK 的协议对象。
