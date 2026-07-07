# 智能数学教学助手 — 平台规格说明

## 目标概述
- 提供面向**高中数学教师**的 AI 教学助手桌面应用，帮助教师搜索数学知识点、生成教案、组卷出题。
- 教师通过 Flutter 桌面端使用，AI 能力由本地 Python 子进程提供，结构化数据存 SQLite，生成内容存本地文件系统。
- 无需云服务器、无需数据库服务器、无需对象存储——拿到安装包双击即用。

## 核心功能

1. 数学知识点搜索与学习文档生成
   - 教师输入知识点名称（如"一元二次方程"），AI 自动搜索网络资料、Bilibili 视频、相关练习题。
   - 生成结构化的 Markdown 学习文档（概念 → 讲解 → 视频推荐 → 练习题）。
2. 教案生成
   - 教师指定知识点和课时，AI 生成包含教学目标、重难点、教学步骤、例题和课后作业的完整教案。
3. 试卷组卷
   - 按题型、难度、题量、分值生成结构化试卷。
   - 支持新高考数学模板（单选 + 多选 + 填空 + 解答）。
   - 从 SQLite 题库抽题，不足时 LLM 补题。
   - 试卷保存为 JSON + Markdown 双格式，可导出打印。
4. 题库管理
   - 教师可手动录入、批量导入题目。
   - 题目支持 LaTeX 数学公式，按知识点和难度分类。
   - SQLite 存储，未来可切 PostgreSQL。

## 技术栈

- **桌面端**：Flutter（Windows / macOS）
  - 聊天界面 + 文件面板
  - 以子进程拉起 Python AI 后端
  - 通过本地 HTTP/SSE 与后端通信
- **AI 端**：Python 3.13 + FastAPI
  - Agent/Skill/Tool 分层架构
  - 意图识别 → Agent 调度 → Skill 编排 → Tool 执行
  - Agent 循环 yield SSE 事件流给前端
  - LLM：deepseek-ve-pro（兼容 OpenAI Chat Completions）
  - 搜索：Tavily API
  - MCP：Filesystem MCP（读写本地文件）
- **数据存储**：SQLite + 本地文件系统
  - 结构化数据：SQLite（SQLAlchemy ORM 抽象，一行配置切 PostgreSQL）
  - 文档输出：Markdown 文件（`data/files/`）
  - 日志：SQLite 表 + JSONL 文件（`data/logs/`）

## 架构模式

```text
Flutter App (教师桌面 UI)
    │  启动 Python 子进程
    │  HTTP/SSE (127.0.0.1:8001)
    ▼
FastAPI (Python AI 子进程)
    │
    ├── Intent Layer    (意图识别与路由)
    ├── Agent Layer     (Agent 循环，yield SSE 事件流)
    ├── Skill Layer     (搜索/组卷/教案编排)
    ├── Tool Layer      (web_search / generate_document / query_db / read_file / write_file)
    ├── Guard Layer     (敏感操作授权，Flutter 端弹窗确认)
    ├── Storage Layer   (SQLAlchemy ORM + FileStore)
    └── Logging Layer   (业务过程 + 操作审计)
    │
    ▼
SQLite (smart_learn.db) + data/files/ 本地目录
```

## 数据模型概要

**SQLite 表（SQLAlchemy ORM）：**
- `knowledge_points` — 高中数学知识点树
- `questions` — 题库（题干、选项、答案、解析、知识点、难度）
- `papers` — 试卷（结构、题目列表、Markdown、难度分布）
- `exam_templates` — 考试模板（新高考/全国卷）
- `teacher_profiles` — 教师偏好与教学进度
- `operation_logs` — 操作审计日志

**本地文件（FileStore）：**
- `data/files/lesson_plans/` — 生成的教案 Markdown
- `data/files/papers/` — 试卷导出 Markdown
- `data/files/documents/` — 学习文档 Markdown

## API 设计（关键接口）

- `POST /api/ai/query` — AI 问答主入口（SSE 流式返回：搜索知识点 / 组卷 / 教案生成）
- `GET /health` — 健康检查（Flutter 轮询确认后端就绪）
- `POST /api/approval/{id}/confirm` — 教师确认敏感操作
- `POST /api/approval/{id}/cancel` — 教师取消敏感操作
- `GET /mcp/servers` — MCP Server 状态
- `GET /mcp/tools` — 可用 Tool 列表

## AI Agent 能力

### 数学知识点搜索
- 输入：知识点名称
- 流程：web_search(概念) → web_search(Bilibili视频) → web_search(练习题) → generate_document → write_file 保存 Markdown
- 输出：结构化学习文档（Markdown）

### 教案生成
- 输入：知识点、课时、年级
- 流程：generate_document → write_file 保存
- 输出：教案 Markdown（含教学目标、步骤、例题、作业）

### 试卷组卷
- 输入：题型、题量、难度分布、知识点范围
- 流程：query_db 题库检索 → LLM 补题 → 组装试卷 → 教师预览 → 确认保存
- 输出：试卷 JSON + 可打印 Markdown + 答案解析

## 权限与安全
- 所有数据本地存储，不上传云端
- 文件写操作可选配为敏感操作，Flutter 端弹窗确认
- 外部 API 调用（LLM、Tavily）通过 `.env` 配置密钥
- 本地 HTTP 仅监听 127.0.0.1
- Python 进程由 Flutter 管理生命周期，退出时自动清理

## MVP 路线

1. 第 1 周：SQLite 存储层实现（SQLAlchemy 模型 + FileStore）
2. 第 2 周：Agent 循环改造（yield SSE 事件流）
3. 第 3 周：完整组卷链路（题库抽题 + LLM 补题 + 保存）
4. 第 4 周：教案生成 + 学习文档生成
5. 第 5 周：Flutter 桌面端骨架（聊天界面 + 子进程管理 + SSE 客户端）
6. 第 6 周：敏感操作授权、测试、安装包打包
