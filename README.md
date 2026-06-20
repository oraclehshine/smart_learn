# Smart Learn

Smart Learn 是一个面向教学与学习场景的多端项目。仓库当前重点开发 `ai-service`：用户请求经过意图识别和 Agent 路由后，由 Skill 编排 Tool 完成数学知识检索、教案生成和基础组卷；外部 MCP Tool 通过统一适配器进入同一套 ToolGuard 与 ToolResult 调用链。

## 当前状态

截至 2026-06-20，仓库包含以下可运行或可测试内容：

- FastAPI AI Service 骨架，包括 Query、意图识别、Agent、Skill、Tool 与敏感操作保护层。
- `MathAgent` 可调度数学知识检索、数学教案和数学组卷 Skill。
- Tavily Web Search 与 OpenAI-compatible 文档生成 Tool。
- Filesystem MCP 只读试点，支持启动发现、白名单、动态注册、参数校验和标准结果转换。
- PostgreSQL 初始化迁移脚本，以及一个基础 Spring Boot 视频示例接口。

前端、管理端和移动端目前仍以工程目录和职责说明为主。敏感授权恢复、OSS 正文访问、Playwright MCP、PostgreSQL MCP 与完整日志持久化尚未完成。

## 目录结构

```text
smart_learn/
├── code/
│   ├── ai-service/      # FastAPI、Agent、Skill、Tool、MCP
│   ├── backend/         # Spring Boot 后端
│   ├── front/           # 用户 Web 端骨架
│   ├── admin/           # 管理端骨架
│   ├── mobile/          # 移动端骨架
│   ├── postgres/        # PostgreSQL 容器初始化
│   └── docker-compose.yml
├── script/
│   └── db/              # 数据库迁移和执行脚本
└── README.md
```

项目文档、开发日志、`.env*`、本机 MCP 配置、缓存和构建产物由根目录 `.gitignore` 排除，不会推送到仓库。

## AI Service 调用链

```text
FastAPI Query
  -> 提示词摘取
  -> 小模型意图识别
  -> Agent Registry
  -> Agent
  -> Skill Registry
  -> Skill
  -> Tool Registry
  -> ToolGuard
  -> 原生 Tool 或 MCP Tool
  -> ToolResult
```

当前数学任务路由：

| 意图 | Agent | Skill |
| --- | --- | --- |
| `math_knowledge_learning` | `math_agent` | `math_knowledge_websearch` |
| `math_lesson_plan_generation` | `math_agent` | `lesson_plan_generation` |
| `math_paper_generation` | `math_agent` | `paper_generation` |

## 本地运行 AI Service

进入 AI Service 目录：

```powershell
cd code\ai-service
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

在本机创建 `code/ai-service/.env`，按需配置以下变量：

```env
AI_SERVICE_DATABASE_URL=
AI_SERVICE_TAVILY_API_KEY=
AI_SERVICE_LLM_API_KEY=
AI_SERVICE_LLM_MODEL=deepseeek-ve-pro
AI_SERVICE_LLM_BASE_URL=
AI_SERVICE_MCP_ENABLED=false
AI_SERVICE_MCP_CONFIG_PATH=config/mcp_servers.local.yaml
```

`.env` 和 `.env.example` 均不会进入 Git。不要把 API Key、数据库密码或远程连接地址写入源码。

启动服务：

```powershell
python -m uvicorn app.main:app --host 127.0.0.1 --port 8001 --reload
```

常用地址：

- 健康检查：`http://127.0.0.1:8001/health`
- OpenAPI：`http://127.0.0.1:8001/docs`
- MCP Server 状态：`http://127.0.0.1:8001/mcp/servers`
- 已注册 MCP Tool：`http://127.0.0.1:8001/mcp/tools`

## 测试

普通测试不会启动第三方 MCP 进程：

```powershell
cd code\ai-service
python -m pytest -q -p no:cacheprovider
```

运行真实 Filesystem MCP 集成测试：

```powershell
$env:AI_SERVICE_RUN_MCP_INTEGRATION_TESTS="true"
python -m pytest tests\mcp_integration\test_filesystem_integration.py -q -p no:cacheprovider
```

该测试需要本机能够执行 `npx.cmd`，并需要先创建未提交的 `config/mcp_servers.local.yaml`。

## Docker Compose

`code/docker-compose.yml` 定义了 Spring Boot、FastAPI、PostgreSQL、Redis、Redpanda、MinIO、用户前端和管理端容器。

```powershell
cd code
docker compose up --build
```

Compose 文件里的账号只用于本地开发。部署前必须通过环境变量或 Secret 管理系统替换默认值，并限制 PostgreSQL、MinIO、Redis 与消息队列的网络访问范围。

## 数据库迁移

迁移文件位于 `script/db/migration`。可以使用 PowerShell 脚本或 Python 脚本执行：

```powershell
cd script
.\db\run-migrations.ps1 -HostName localhost -Port 5432 -Database smartlearn -Username smart -Password your_password
```

也可以通过环境变量运行 Python 版本：

```powershell
$env:PGHOST="localhost"
$env:PGPORT="5432"
$env:PGDATABASE="smartlearn"
$env:PGUSER="smart"
$env:PGPASSWORD="your_password"
python .\db\run-migrations.py
```

## 安全约束

- Skill 调用 Tool 时必须经过 `ToolGuard`。
- MCP Server 和 Tool 必须进入本地白名单，不能由用户提示词动态安装。
- 修改用户数据、写文件和进程控制类 Tool 必须进入授权流程。
- 外部响应需要转换为标准 `ToolResult`，并限制进入 Agent 上下文的数据大小。
- 提交前检查暂存区，确认 `.env`、本机配置、日志和构建产物没有进入 Git。
