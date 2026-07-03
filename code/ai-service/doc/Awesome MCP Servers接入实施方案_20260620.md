# Awesome MCP Servers 接入实施方案

## 1. 文档目的

`Awesome MCP Servers` 是 MCP Server 的分类目录，仓库地址为：

```text
https://github.com/punkpeye/awesome-mcp-servers
```

它收录本地服务、云端服务、数据库、浏览器、文件系统、教育、搜索和数据可视化等 MCP Server，并通过图例标出官方实现、开发语言、运行位置与操作系统。目录还与 Glama 的网页目录同步。

这个仓库不能直接作为一个 MCP Server 部署。正确做法是从目录中选择具体服务器，审核代码和权限，再把选中的服务器接入 `ai-service`。

本方案要解决的问题很明确：让现有 Agent 和 Skill 调用第三方 MCP Tool，同时继续执行项目自己的敏感操作检查、授权等待、统一结果转换和日志落库。

## 当前实施进度（2026-06-20）

第一阶段代码已经落地：

- 安装 MCP Python SDK `1.28.0`，并将依赖写入 `requirements.txt`。
- 完成 YAML 配置模型、白名单、风险等级、`stdio` 与 Streamable HTTP 客户端。
- 完成 `McpClientManager`、后台异步运行器、结果转换和 `McpToolAdapter`。
- Tool Registry 已支持动态注册，FastAPI 启动时可发现并注册已启用的 MCP Tool。
- 增加 `/mcp/servers` 和 `/mcp/tools` 状态接口。
- Filesystem MCP 固定为 `@modelcontextprotocol/server-filesystem@2026.1.14`，只开放 5 个读取类 Tool。
- 已通过真实 MCP 调用读取 `doc/单Agent调用不同Skill完成任务验证.md`，返回标准 `ToolResult`。

当前实现采用同步业务链加后台异步 MCP 运行器。这样现有 Agent、Skill 和 Tool 不需要立即重写；文档第 9 节的全链路异步改造保留为下一阶段工作。

## 2. 实现目标

第一阶段不追求接入数量，先验证接入机制。当前能力如下：

- `ai-service` 能连接 `stdio` 和 Streamable HTTP 两类 MCP Server。
- 启动时读取固定白名单，连接服务器并执行 `list_tools`。
- 将第三方 Tool 转换为项目内部可识别的 Tool，供 Skill 通过注册表调用。
- MCP 调用经过 `ToolGuard`；生产配置必须显式填写 `allowed_tools`，写入和进程控制类 Tool 需要授权。
- 调用结果已经转换为 `ToolResult`。`tool_calls`、操作日志和 MCP 状态持久化还没有接入完整业务链。
- 单个 MCP Server 失败时只影响对应 Tool，不拖垮 FastAPI 主服务。

暂不支持 Agent 自动搜索 Awesome 目录、自动下载并运行任意服务器。这个行为会把第三方代码执行权直接交给模型，风险太大。

## 3. 预期效果

Skill 不需要理解 MCP 会话、传输方式或第三方返回结构，只面对本地 Tool 名称：

```python
tool = get_tool("mcp.filesystem.read_text_file")
result = ToolGuard().run_tool(
    tool,
    {"path": "doc/架构设计文档.md"},
)
```

第三方 MCP Server 在进程外运行。`ai-service` 负责连接、发现和调用；返回数据经过裁剪与转换后再交给 Skill。

预期调用链如下：

```mermaid
flowchart TD
    U[用户请求] --> API[FastAPI 查询接口]
    API --> I[意图识别]
    I --> A[Agent]
    A --> S[Skill]
    S --> R[本地 Tool Registry]
    R --> G[ToolGuard]
    G -->|本地 Tool| LT[Local Tool]
    G -->|外部 MCP Tool| MA[McpToolAdapter]
    MA --> MM[McpClientManager]
    MM --> FS[Filesystem MCP]
    MM -.->|未启用| PW[Playwright MCP]
    MM -.->|未启用| PG[PostgreSQL MCP]
    MM -.->|后续接入| OT[其他白名单 MCP]
    LT --> TR[ToolResult]
    FS --> TR
    PW --> TR
    PG --> TR
    OT --> TR
    TR --> L[Tool 与业务日志]
    TR --> S
```

## 4. 与现有模块的关系

### 4.1 API 层

`app/api` 不直接连接第三方 MCP Server。API 仍然只接收用户请求并调用 `QueryService`；当前已经提供两个只读状态接口：

```text
GET /mcp/servers
GET /mcp/tools
```

接口不会返回启动命令、参数、URL 或 Secret，也不能修改 Server 配置。正式部署时仍需由后端网关补充管理员鉴权。

### 4.2 Agent 层

Agent 不区分本地 Tool 和 MCP Tool。`MathAgent` 仍然选择 Skill，Skill 再通过 Tool Registry 获取能力。

例如，数学知识点 Skill 可以继续使用当前 Tavily HTTP Tool，也可以改为 `tavily-mcp` 适配器；对 MathAgent 而言，两者没有区别。

### 4.3 Skill 层

Skill 负责决定调用顺序和业务组合。下表同时标注当前调用和候选能力：

| Skill | 当前实现 | MCP 候选能力 |
| --- | --- | --- |
| `math_knowledge_websearch` | 原生 `web_search` 与 `generate_document` | 浏览器核验、文件读取 |
| `lesson_plan_generation` | 原生 `generate_document` | 文件读取、PostgreSQL 只读查询 |
| `paper_generation` | 原生 `generate_document` | PostgreSQL 只读题库查询 |
| `math_problem_explanation` | 尚未实现 | 搜索、文件读取 |

Skill 不能绕过 `ToolGuard` 直接调用 `McpClientManager`。

### 4.4 Tool Registry

`app/tools/registry.py` 已经同时支持原生 Tool 静态注册和 MCP Tool 动态注册，并使用 `RLock` 保护读写：

```text
本地 Tool：generate_document
本地 Tool：web_search
MCP Tool：mcp.filesystem.read_text_file
候选 Tool：mcp.playwright.browser_navigate（未启用）
候选 Tool：mcp.postgres.query（未启用）
```

外部 Tool 使用 `mcp.{server_name}.{tool_name}` 命名，避免不同服务器出现重名。

### 4.5 ToolGuard 与授权层

每个 MCP Tool 在注册时必须得到风险等级：

| 风险等级 | 示例 | 默认策略 |
| --- | --- | --- |
| `read_only` | 读取文档、只读查询、网页抓取 | 可直接执行 |
| `external_network` | 搜索、访问外部网页 | 记录目标域名后执行 |
| `write_limited` | 在指定输出目录写文件 | 需要路径范围检查 |
| `sensitive_write` | 修改用户、更新数据库、发送消息 | 必须等待用户授权 |
| `process_control` | 执行命令、启动程序 | 默认禁用 |

第三方描述中的“只读”不能直接作为安全结论。项目配置必须显式声明风险等级；未声明时按 `sensitive_write` 处理。

### 4.6 日志与数据库

现有 `tool_calls` 继续记录每次调用，建议在 `metadata` 中增加：

```json
{
  "source": "mcp",
  "server_name": "filesystem",
  "external_tool_name": "read_text_file",
  "transport": "stdio",
  "config_version": "filesystem-1",
  "response_truncated": false
}
```

`business_process_logs` 记录 Skill 为什么调用该 Tool；`operation_logs` 记录连接失败、进程退出、授权结果和管理员操作。日志里不能保存 API Key、Authorization Header、数据库密码或完整环境变量。

## 5. 首批 MCP Server 选型

第一批只接三个服务器，先完成读取类调用；搜索仍保留现有 Tavily HTTP Tool，避免同时改两套搜索链路。

### 5.1 Filesystem MCP

来源优先选择 MCP 官方参考实现：

```text
https://github.com/modelcontextprotocol/servers
```

用途：读取 `ai-service/doc`、测试资料和指定教学资源目录。只允许访问配置中的根目录，不能把用户主目录或磁盘根目录暴露给服务器。

首批开放 Tool：

- 列出允许目录中的文件
- 读取文本文件
- 查询文件元信息
- 搜索文件名或受限文本

写入、移动和删除操作首批关闭。

### 5.2 Microsoft Playwright MCP

仓库地址：

```text
https://github.com/microsoft/playwright-mcp
```

用途：打开知识点资料页面、检查 Bilibili 推荐链接是否可访问、读取网页标题和正文片段。它不负责替代 Tavily 搜索，而是验证搜索结果和读取目标页面。

首批限制：禁止下载文件，禁止访问内网地址，禁止提交账号密码；每次调用设置页面数量、域名和总时长上限。

### 5.3 PostgreSQL MCP

候选仓库：

```text
https://github.com/crystaldba/postgres-mcp
```

用途：开发环境下读取题库、教案索引、内容资产索引和调用日志。首批使用专门的只读数据库账号，不能使用当前数据库管理员账号。

SQL 还需经过本地策略检查：只允许 `SELECT`、`EXPLAIN` 和受控元数据查询；禁止多语句、DDL、DML、复制命令以及读取系统文件的函数。

## 6. 后续候选

下列项目先记录，不放进首批运行环境：

| 项目 | 地址 | 处理意见 |
| --- | --- | --- |
| Tavily MCP | `https://github.com/tavily-ai/tavily-mcp` | 与现有 `web_search` 对比稳定性后再决定是否替换 |
| GitHub MCP Server | `https://github.com/github/github-mcp-server` | 后续用于读取仓库、Issue 和 PR；写操作需授权 |
| 1MCP 聚合器 | `https://github.com/1mcp-app/agent` | MCP 数量增加后再评估，首批不引入额外转发层 |
| Mermaid MCP | 从 Awesome 目录筛选 | 没有完成代码审计前，继续用 Mermaid CLI 或项目内适配器 |

## 7. 代码目录规划

2026-06-20 已落地的代码结构：

```text
app/
├─ integrations/
│  └─ mcp/
│     ├─ __init__.py
│     ├─ models.py
│     ├─ exceptions.py
│     ├─ config_loader.py
│     ├─ async_runtime.py
│     ├─ bootstrap.py
│     ├─ client.py
│     ├─ client_manager.py
│     └─ result_mapper.py
├─ tools/
│  ├─ mcp_tool_adapter.py
│  └─ registry.py
├─ guard/
│  ├─ mcp_policy.py
│  ├─ sensitive_registry.py
│  └─ approval_service.py
├─ api/
│  └─ routes_mcp.py
└─ main.py

config/
├─ mcp_servers.example.yaml
└─ mcp_servers.local.yaml

tests/
└─ mcp_integration/
   ├─ test_config_loader.py
   ├─ test_result_mapper.py
   ├─ test_mcp_tool_adapter.py
   ├─ test_tool_registry.py
   └─ test_filesystem_integration.py
```

`mcp_servers.local.yaml` 存放本地启动参数并加入 `.gitignore`；仓库只提交不含密钥的 example 文件。测试目录不能命名为 `tests/mcp`，否则会遮住官方 Python 包 `mcp`。

## 8. 已实现的类与职责

### 8.1 配置与数据模型

`models.py` 已定义以下主要模型：

```python
class McpServerConfig(BaseModel):
    name: str
    enabled: bool
    transport: Literal["stdio", "streamable_http"]
    command: str | None
    args: list[str]
    url: str | None
    env_names: list[str]
    allowed_tools: list[str]
    denied_tools: list[str]
    timeout_seconds: int
    max_response_bytes: int


class McpToolDescriptor(BaseModel):
    local_name: str
    server_name: str
    external_name: str
    description: str
    input_schema: dict
    risk_level: str
```

配置模型只保存环境变量名称，不保存 Secret 值。启动子进程时再从 `.env` 读取并注入。

### 8.2 ConfigLoader

`config_loader.py` 读取 YAML，完成字段校验、重复名称检查、路径规范化和环境变量白名单检查。命令行参数不能由用户提示词拼接。

### 8.3 传输创建

项目没有单独创建 `transport_factory.py`。`McpClient.session()` 根据 Server 配置选择 SDK 传输：

- `stdio`：启动固定命令并通过标准输入输出通信。
- `streamable_http`：连接固定 HTTPS 地址。

HTTP 地址只能来自配置文件。当前模型要求使用 HTTPS，并拒绝 localhost 和回环地址；更完整的内网网段与重定向检查仍待补充。

### 8.4 McpClient

`client.py` 封装单个 Server 的短会话，提供：

```python
async def session() -> AsyncIterator[ClientSession]
async def list_tools() -> list[McpToolDescriptor]
async def call_tool(name: str, arguments: dict) -> CallToolResult
```

每次 `list_tools` 或 `call_tool` 都建立会话、执行 `initialize`，完成后关闭传输。Client 负责协议调用并重复检查 Tool 白名单；风险等级和用户授权由本地策略与 ToolGuard 处理。

### 8.5 McpClientManager

`client_manager.py` 管理 Server 配置、最近一次 Tool 发现快照、脱敏状态和同步调用桥接。FastAPI 启动时执行发现，服务退出时关闭 `AsyncRuntime`。

当前使用短会话，没有连接池、自动重连和失败冷却。单个 Server 发现失败不会中断其他 Server，也不会阻止 FastAPI 原生接口启动。

### 8.6 McpToolAdapter

`mcp_tool_adapter.py` 把一个外部 Tool 包装为本地 Tool。它保存 Server 名称、外部 Tool 名称、输入 Schema 和风险等级，然后把调用交给 `McpClientManager`。

外部响应统一交给 `result_mapper.py` 转换，不能把 SDK 对象直接传入 Agent 上下文。

### 8.7 MCP Tool 动态注册

项目没有单独创建 `mcp_tool_registry.py`。`app/integrations/mcp/bootstrap.py` 获取 `list_tools` 结果，创建 `McpToolAdapter`，再调用 `app/tools/registry.py` 的 `register_tool()`。本地名称冲突时默认拒绝覆盖；关闭服务时按 `mcp.` 前缀移除动态 Tool。

动态注册只发生在 FastAPI 启动阶段。管理员刷新接口尚未实现，普通请求不能触发安装和注册。

### 8.8 McpPolicy

`mcp_policy.py` 当前只把 `write_limited`、`sensitive_write` 和 `process_control` 映射为敏感操作。Tool 白名单、风险等级、超时和响应大小上限保存在 YAML 配置模型中；Filesystem 允许路径由固定启动参数限制。域名策略和数据库 SQL 策略还没有实现。

## 9. 异步调用改造

官方 MCP Python 客户端采用异步调用，而当前项目的 `BaseTool.run()`、`Skill.execute()` 和 `Agent.run()` 都是同步方法。2026-06-20 的实现选择了兼容层：`AsyncRuntime` 在后台线程维护事件循环，`McpClientManager.call_tool_sync()` 将同步 Tool 调用提交到该循环。

后续全链路异步改造可以采用以下接口：

```python
class BaseTool(ABC):
    async def arun(self, arguments: dict) -> ToolResult:
        return await asyncio.to_thread(self.run, arguments)
```

当前 `McpToolAdapter` 仍实现同步 `run()`，尚未提供 `arun()`。移除 `AsyncRuntime` 前，需要逐层增加异步入口：

```text
ToolGuard.arun_tool
BaseSkill.aexecute
BaseAgent.arun
QueryService.handle_query_async
FastAPI async route
```

不要在 FastAPI 请求中直接使用 `asyncio.run()`，否则会与正在运行的事件循环冲突。

## 10. 配置文件示例

`config/mcp_servers.example.yaml` 和本地配置已经采用以下格式。Filesystem MCP 固定为 `@modelcontextprotocol/server-filesystem@2026.1.14`，不能使用 `latest`。

```yaml
servers:
  - name: filesystem
    enabled: true
    transport: stdio
    command: npx
    args:
      - -y
      - "@modelcontextprotocol/server-filesystem@<固定版本>"
      - "F:/smart_learn/smart_learn/code/ai-service/doc"
    env_names: []
    allowed_tools:
      - list_directory
      - read_text_file
      - get_file_info
    denied_tools:
      - write_file
      - move_file
    timeout_seconds: 20
    max_response_bytes: 1048576

  - name: playwright
    enabled: false
    transport: stdio
    command: npx
    args:
      - -y
      - "<按官方 README 固定版本>"
    env_names: []
    allowed_tools:
      - browser_navigate
      - browser_snapshot
    denied_tools: []
    timeout_seconds: 40
    max_response_bytes: 2097152

  - name: postgres
    enabled: false
    transport: stdio
    command: uvx
    args:
      - "<按候选仓库 README 固定版本和只读参数>"
    env_names:
      - AI_SERVICE_MCP_POSTGRES_DSN
    allowed_tools:
      - query
    denied_tools: []
    timeout_seconds: 20
    max_response_bytes: 1048576
```

## 11. 环境变量规划

准备增加：

```env
AI_SERVICE_MCP_ENABLED=false
AI_SERVICE_MCP_CONFIG_PATH=config/mcp_servers.local.yaml
AI_SERVICE_MCP_CONNECT_TIMEOUT_SECONDS=10
AI_SERVICE_MCP_CALL_TIMEOUT_SECONDS=30
AI_SERVICE_MCP_MAX_RESPONSE_BYTES=2097152
AI_SERVICE_MCP_POSTGRES_DSN=
```

`.env.example` 只提供空值和说明。真实 DSN、Token 和 API Key 继续留在本地 `.env`。

## 12. 数据库改动计划

第一阶段的服务器配置保留在 YAML，运行结果使用现有 `tool_calls`。等接入稳定后再增加 Flyway 迁移：

```text
script/db/migration/V3__add_mcp_server_registry.sql
```

计划增加两张表：

### `mcp_servers`

记录 Server 名称、传输类型、配置摘要、启用状态、健康状态、最后检查时间和最近错误。表中不保存启动环境变量的值。

### `mcp_tool_snapshots`

保存最近发现的 Tool 名称、描述、输入 Schema、风险等级、是否允许和发现时间。Schema 变化后可以对比，避免第三方升级悄悄增加写能力。

## 13. 返回结果转换

MCP Tool 可能返回文本、图片、资源链接或结构化内容。`ResultMapper` 按以下规则转换：

- 结构化 JSON 放入 `ToolResult.data.structured_content`。
- 文本内容放入 `ToolResult.data.content`，超过上限时截断并标记。
- 文件和资源只保留允许的 URI 或索引，不自动读取任意本地路径。
- 图片等二进制内容不直接写入数据库，先保存到受控目录或 OSS，再返回索引。
- MCP 协议错误、超时和进程退出映射为固定错误码。

建议错误码：

```text
MCP_SERVER_UNAVAILABLE
MCP_TOOL_NOT_ALLOWED
MCP_TOOL_NOT_FOUND
MCP_ARGUMENT_INVALID
MCP_CALL_TIMEOUT
MCP_RESPONSE_TOO_LARGE
MCP_PROTOCOL_ERROR
```

## 14. 安全要求

第三方 MCP Server 本质上是本地或远程程序，权限不能只看 Tool 名称。实施时必须执行这些约束：

- 仓库、包名、版本、校验值和许可证经过人工审核后才能加入白名单。
- `stdio` Server 使用固定命令和参数，禁止 Shell 拼接，禁止用户输入成为可执行参数。
- 文件系统 Server 只挂载指定目录；PostgreSQL 使用单独的只读账号。
- Streamable HTTP 只连接固定 HTTPS 域名，阻断 localhost、内网地址和云元数据地址。
- 响应设置大小、时间和内容数量上限，避免把大量网页或数据库结果塞进 Agent 上下文。
- 第三方 Tool 增加、删除或修改输入 Schema 时，先禁用变化项并记录告警。
- 所有写操作继续走敏感操作授权；授权记录要关联 `request_id`、`agent_run_id` 和 Tool 名称。

## 15. 测试计划

### 15.1 单元测试

使用假的 MCP Session，不启动真实第三方进程，测试配置解析、名称映射、权限拒绝、超时转换和结果裁剪。

### 15.2 契约测试

对每个选中的 Server 保存一份 Tool Schema 快照。升级版本时重新执行 `list_tools`，发现名称或 Schema 变化则阻止发布。

### 15.3 集成测试

测试环境启动固定版本 MCP Server，执行最小调用：Filesystem 读取测试文件、Playwright 打开本地测试页面、PostgreSQL 执行只读查询。

### 15.4 失败测试

主动验证进程退出、返回非法 JSON、请求超时、响应过大、工具被禁用和授权取消；FastAPI 必须继续提供健康检查。

### 15.5 业务链路测试

该项尚未完成。当前真实测试链路是 `ToolGuard -> McpToolAdapter -> Filesystem MCP -> ToolResult`；后续再把 MCP Tool 接入具体 Skill，并检查 `agent_runs`、`skill_calls`、`tool_calls` 与业务日志能否通过同一个 `request_id` 关联。

## 16. 实施阶段

### 阶段 A：客户端基础（已完成）

增加 MCP SDK、配置模型、短会话 Client、后台异步运行器和结果转换；使用 Fake Manager 完成适配器单元测试。

### 阶段 B：全链路异步（待实施）

给 ToolGuard、Skill、Agent 和 QueryService 增加异步入口，保持现有同步 Tool 可运行。测试通过后，FastAPI 请求改走异步链路。

### 阶段 C：Filesystem 试点（已完成）

只接 Filesystem MCP，只读开放 `doc` 目录。验证动态发现、Tool 注册、路径限制、日志和失败隔离。

### 阶段 D：浏览器与数据库（未开始）

接入 Playwright MCP 和 PostgreSQL MCP。Playwright 限制域名与下载，PostgreSQL 使用只读账号并限制 SQL 类型。

### 阶段 E：运行状态与 Schema 快照（部分完成）

只读状态接口已经完成；管理员鉴权、健康监控持久化、Tool Schema 快照表和数据库迁移仍待开发。

## 17. 验收标准

当前 Filesystem 试点已经通过启动发现、标准结果、白名单和失败隔离测试。完整 MCP 方案仍需满足下列检查：

- `ai-service` 启动时能连接已启用 Server，禁用项不会启动进程。
- Skill 可以通过本地名称调用 MCP Tool，且收到标准 `ToolResult`。
- 未在白名单中的 Tool 无法注册，写操作会进入授权流程。
- Server 崩溃或超时不会中断其他 Tool 和健康接口。
- Secret 不出现在日志、错误响应或数据库字段中。
- Tool Schema 变化能被契约测试发现。
- Filesystem、Playwright 和 PostgreSQL 的限制策略各有集成测试。
- 现有本地 Tool 测试继续通过，不因 MCP 改造而失效。

## 18. 明确不做的事情

首批实现不允许 Agent 从 Awesome 目录自动选择并安装项目，不运行来源不明的 `npx -y` 包，也不把数据库管理员账号交给 PostgreSQL MCP。

Awesome MCP Servers 只用于人工选型。真正进入生产配置的服务器必须固定仓库、版本、权限和可调用 Tool；这是整个接入方案的边界。

## 19. 参考地址

- Awesome MCP Servers：`https://github.com/punkpeye/awesome-mcp-servers`
- Awesome MCP 网页目录：`https://glama.ai/mcp/servers`
- MCP 官方说明：`https://modelcontextprotocol.io/`
- MCP 官方参考 Servers：`https://github.com/modelcontextprotocol/servers`
- MCP Python SDK：`https://github.com/modelcontextprotocol/python-sdk`
- Microsoft Playwright MCP：`https://github.com/microsoft/playwright-mcp`
- PostgreSQL MCP 候选：`https://github.com/crystaldba/postgres-mcp`
- Tavily MCP：`https://github.com/tavily-ai/tavily-mcp`
- GitHub MCP Server：`https://github.com/github/github-mcp-server`
