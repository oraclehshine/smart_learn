# Smart Learn Desktop — 架构设计文档

## 1. 概述

Smart Learn Desktop 是面向高中数学教师的 AI 教学助手桌面客户端，采用 Flutter 实现，支持 Windows / macOS / Linux。应用以后台 Python FastAPI 子进程为 AI 引擎，通过本地 HTTP/SSE 通信，SQLite 存储结构化数据，本地文件系统管理生成资料。

## 2. 整体架构

```text
┌──────────────────────────────────────────────────────────────┐
│                       Flutter Desktop App                     │
│                                                               │
│  ┌──────────┐  ┌───────────────────────────────────────────┐ │
│  │          │  │              顶部工具栏 (56px)              │ │
│  │  侧边栏   │  │  ───────────────────────────────────────── │ │
│  │ (260px)  │  │                                            │ │
│  │          │  │           内容区域 (路由切换)                │ │
│  │  💬 对话  │  │                                            │ │
│  │  📋 任务  │  │  ┌──────────────────────────────────────┐ │ │
│  │  🔍 搜索  │  │  │  ChatScreen / TaskHubScreen           │ │ │
│  │  📁 资料  │  │  │  SearchScreen / ResourceScreen        │ │ │
│  │ ──────── │  │  └──────────────────────────────────────┘ │ │
│  │  👤 个人  │  │                                            │ │
│  └──────────┘  └───────────────────────────────────────────┘ │
│                                                               │
│  ┌──────────────────────────────────────────────────────┐    │
│  │              模态对话框层 (Dialogs)                     │    │
│  │  个人中心 · 任务执行 · 文件预览 · 教学画像 · 模型配置    │    │
│  └──────────────────────────────────────────────────────┘    │
│                                                               │
│  ┌──────────────────────────────────────────────────────┐    │
│  │              服务层 (Services)                         │    │
│  │  AIService │ ProcessManager │ FileStore │ ProfileSvc │    │
│  └──────────────────────────────────────────────────────┘    │
│                                                               │
│  ┌──────────────────────────────────────────────────────┐    │
│  │              状态管理 (State)                          │    │
│  │  ChatState │ TaskState │ SearchState                  │    │
│  │  ResourceState │ ProfileState │ ApprovalState         │    │
│  └──────────────────────────────────────────────────────┘    │
└──────────────────────────────────────────────────────────────┘
                           │ HTTP/SSE (127.0.0.1:8001)
                           ▼
┌──────────────────────────────────────────────────────────────┐
│                   Python AI 子进程                            │
│        FastAPI + Agent/Skill/Tool 分层架构                    │
│        + ToolGuard 敏感操作审批                               │
│        SQLite + 本地文件系统                                  │
└──────────────────────────────────────────────────────────────┘
```

## 3. 页面架构

### 3.1 主页面 — AI 对话 (ChatScreen)

**路由**: `/chat`

**布局**: 桌面端采用三栏布局（侧边栏 + 对话列表 + 聊天区）

**功能描述**:
- 与主 Agent 进行自然语言对话，支持多轮上下文
- SSE 流式接收 AI 回复，实时渲染 Markdown + LaTeX 公式
- 消息气泡支持复制（右键菜单）、保存到资料库
- 左侧对话列表 280px 宽（可拖拽调整），显示历史对话
- 输入框支持文本 + 图片（选择文件），数学公式快捷输入

**对话管理**:
- **保存对话**: 顶部工具栏 [💾] 按钮 或 `Ctrl+S`，将当前对话完整存储至 SQLite
- **删除对话**: 顶部工具栏 [🗑] 按钮 或 `Ctrl+D`，二次确认后删除当前对话及所有关联消息
- **新建对话**: 顶部工具栏 [+] 按钮 或 `Ctrl+N`，创建空白会话
- 对话列表右键菜单支持重命名、导出、删除

**敏感工具审批 (类似 Codex CLI)**:
当 AI Agent 调用涉及敏感操作的工具时（如写文件、执行外部命令、修改配置），ToolGuard 会拦截请求并通过 SSE 向 Flutter 端发送 `approval_required` 事件。界面表现为对话流中插入一张**审批卡片**：

```
审批卡片结构：
┌──────────────────────────────────────────┐
│  ⚠️  敏感操作确认                          │
│  ─────────────────────────────────────── │
│  工具名称: write_file                     │
│  操作描述: 将生成的教案写入                 │
│            data/files/lesson_plans/       │
│           一元二次方程教案.md              │
│  风险等级: ⚠ 中等                         │
│  ─────────────────────────────────────── │
│  [拒绝]           [允许本次]  [始终允许]    │
└──────────────────────────────────────────┘
```

- 用户选择后，Flutter 调用 `POST /api/approval/{id}/confirm` 或 `/cancel`
- 审批卡片随消息流内联展示，不跳出对话上下文
- 支持「始终允许」快捷操作：将该工具 + 参数模式加入白名单，后续同类操作不再弹窗
- 已通过的审批在消息流中显示为「✓ 已允许」折叠卡片
- 已拒绝的审批显示为「✗ 已拒绝」折叠卡片

**顶部工具栏**:
```
┌──────────────────────────────────────────────────────────┐
│  对话  │  对话标题...           [💾] [🗑] [⛶]  [👤 张老师] │
└──────────────────────────────────────────────────────────┘
```

**接入 Agent**:
- 默认接入主 Agent，由意图识别自动路由到子 Agent
- 可手动指定 Agent（输入框下拉菜单选择）

**关键交互**:
- 消息右键 → 复制 / 保存 / 分享 / 重新生成
- 代码块右上角 [复制] 按钮（hover 显示）
- 点击 Mermaid 图 → 全屏预览对话框
- 审批卡片独立于消息气泡，以系统消息形态插入

**数据流**:
```
用户输入 → ChatState.sendMessage()
  → AIService.postQuery(SSE)
  → 逐 token 更新 ChatState.currentMessage
  → UI 增量渲染 Markdown
  → [若收到 approval_required] → 插入 ApprovalCard
  → 用户操作 → AIService.confirm/cancelApproval()
  → 继续 SSE 流
  → 完成 → 写入 SQLite 对话历史
```

### 3.2 任务中心 (TaskHubScreen)

**路由**: `/tasks`

**布局**: 内容区域展示 2–3 列任务卡片网格

**功能描述**:
- 常规任务快捷入口，每个任务对应一个 Skill
- 任务卡片展示名称、描述、最近使用时间
- 点击任务 → 弹出任务专属表单对话框 → 确认 → 执行 → 结果展示

**预置任务列表**:

| 任务 | 对应 Skill | 输入参数 | 输出 |
|------|-----------|---------|------|
| 教案生成 | `lesson_plan_generation` | 知识点、课时、年级 | 教案 Markdown |
| PPT 生成 | `ppt_generation` (待实现) | 知识点、页数要求 | PPT 文件 |
| 试卷错题分析 | `error_analysis` (待实现) | 学生答案 / 试卷图片 | 分析报告 |
| 知识助手 | `math_knowledge_websearch` | 知识点名称 | 7 章学习文档 + Mermaid 图 |
| 试卷组卷 | `paper_generation` | 题型 / 难度 / 题量 | 试卷 JSON + Markdown |

**任务执行流程**:
```
TaskHubPanel (点击任务卡片)
  → TaskFormDialog (模态对话框填写参数)
  → 确认执行
  → TaskState.execute(task, params)
  → AIService.postQuery(SSE)
  → TaskProgressDialog (实时展示进度)
  → 完成 → 结果预览 + [保存到资料] [在对话中讨论]
```

**任务卡片设计**:
- 图标 + 标题 + 简述 + 最近使用时间
- hover: translateY -2px + 阴影增强
- 支持右键菜单：开始任务 / 查看历史
- 卡片 min-width 280px，2–3 列自适应网格

### 3.3 搜索页面 (SearchScreen)

**路由**: `/search`

**功能描述**:
- 接入 Tavily 搜索 API，支持关键词搜索
- 搜索结果展示：标题、URL、摘要、相关度
- 每条结果支持「保存到资料库」，标记为已选
- 已保存结果可在后续 Agent 调用时作为附加上下文传入
- 搜索历史记录

**搜索上下文管理**:
- 用户可对某次搜索的选中结果命名（如"不等式备课素材"）
- 在对话页面可通过 `@素材名` 引用已保存的搜索结果
- 搜索上下文作为 Agent 调用的 `extra_context` 参数传递

**数据流**:
```
搜索关键词 → SearchState.search(query)
  → AIService.callTool("web_search", {query})
  → 结果列表渲染
  → 用户选择 → SearchState.saveSelected(results)
  → 写入 SQLite saved_searches 表
```

**关键交互**:
- 搜索结果卡片 → 点击展开全文摘要
- 左滑 → 保存 / 忽略
- 长按 → 预览网页内容（WebView）
- 搜索栏支持语音输入

### 3.4 资料管理页面 (ResourceScreen)

**路由**: `/resources`

**布局**: 内容区域为表格视图（可切换网格）

**功能描述**:
- 管理本地文件系统中的 AI 生成资料和用户导入资源
- 文件浏览：表格列表 / 网格双视图
- 支持预览（Markdown、图片、PDF）、重命名、删除、分享
- 按类型筛选 Chips + 搜索框 + 表头排序
- 存储空间占用进度条

**关键交互**:
- 表头排序（名称 / 类型 / 大小 / 日期）
- 双击文件 → 预览对话框
- 右键文件 → 操作菜单（预览 / 重命名 / 删除 / 导出 / 分享）
- 搜索框 → 文件名筛选
- 拖拽文件到对话页 → 作为引用上下文

### 3.5 个人中心 (模态对话框)

**入口**: 侧边栏底部 👤 按钮 或 `Ctrl+,` 快捷键

个人中心以**模态对话框**形式呈现，不占用路由，不遮挡侧边栏：

```
┌ 个人中心 ───────────────────────────────────────────┐
│                                              [✕]   │
│  ────────────────────────────────────────────────── │
│         ┌──────────┐                                │
│         │   🧑‍🏫    │  ← 点击更换头像                   │
│         └──────────┘                                │
│         张老师 / zhang@school.edu                    │
│  ────────────────────────────────────────────────── │
│  教学画像: 启发式 · 高一 · 数学           [编辑]     │
│  ────────────────────────────────────────────────── │
│  模型配置:                                           │
│  ⚙ 默认模型  gpt-5.4-mini  ✓              [展开 ▾]  │
│  🎨 生图模型  gpt-image-2   ✓              [展开 ▾]  │
│  [+ 添加新模型]                                      │
│  ────────────────────────────────────────────────── │
│  审批白名单: 3 条规则                      [管理]     │
│  ────────────────────────────────────────────────── │
│  设置: 主题 [跟随系统 ▼]  后端端口 [8001]            │
└─────────────────────────────────────────────────────┘
```

子级操作均以模态对话框呈现：
- 教学画像编辑 → `TeachingProfileDialog`
- 模型配置新增/编辑 → `ModelConfigDialog`
- 白名单管理 → `WhitelistDialog`
- 头像选择 → `AvatarPickerDialog`

#### 3.5.1 教学画像设置

| 字段 | 类型 | 选项 / 说明 |
|------|------|------------|
| 教学风格 | 枚举 | 启发式 / 讲授式 / 探究式 / 练习式 / 自定义 |
| 教授年级 | 枚举 | 高一 / 高二 / 高三 / 初中 / 小学 |
| 教授学科 | 枚举 | 数学 / 物理 / 化学 / 自定义 |

教学画像数据用于影响 Agent 回复风格：
- 启发式 → 文档中包含更多「想一想」「思路分析」引导
- 讲授式 → 文档更注重定义→定理→推导的线性讲解
- 探究式 → 文档增加探究问题和开放讨论环节

画像通过 `POST /api/ai/query` 的 `teacher_profile` 字段传递给后端。

#### 3.5.2 密钥管理

每个模型配置为一个独立的配置项，支持 4 种模型类型：

| 模型类型 | 用途 | 必填字段 |
|---------|------|---------|
| **默认模型** | LLM 对话与文本生成 | URL, 模型ID, API密钥 |
| **生图模型** | 图片生成 (Mermaid → PNG / PPT 配图) | URL, 模型ID, API密钥 |
| **Embedding 模型** | 文本向量化 (RAG 检索增强) | URL, 模型ID, API密钥 |
| **视频模型** | 视频理解 / 生成 (预留) | URL, 模型ID, API密钥 |

配置操作：
- **新增**: 点击 `+ 添加新模型配置` → 弹出 ModelConfigDialog
- **编辑**: 展开配置卡片 → 修改字段 → 保存
- **删除**: 展开配置卡片 → [🗑 删除] → 二次确认
- **测试连接**: 展开配置卡片 → [测试连接] → 显示 ✓成功 / ✗失败及原因
- **密钥隐藏**: 默认以 🔒 `sk-xxx...xxxx` 形式掩码显示，点击眼睛图标可临时展示明文

配置存储于客户端 SQLite `model_configs` 表，通过 `POST /api/ai/query` 的 `model_configs` 字段注入后端环境变量。

## 4. 侧边栏导航

```text
┌────────────────────┐
│                    │
│    Smart Learn     │  ← Logo (40px)
│                    │
│  ┌────────────────┐│
│  │ 💬  对话       ││  ← 选中: 主色半透明背景 + 左侧 3px 指示条
│  └────────────────┘│
│  ┌────────────────┐│
│  │ 📋  任务       ││     hover: 浅色背景
│  └────────────────┘│
│  ┌────────────────┐│
│  │ 🔍  搜索       ││
│  └────────────────┘│
│  ┌────────────────┐│
│  │ 📁  资料       ││
│  └────────────────┘│
│                    │
│  ───────────────── │  ← 分割线
│                    │
│  ┌────────────────┐│
│  │ 👤  个人中心    ││  ← 打开模态对话框
│  └────────────────┘│
│                    │
└────────────────────┘
```

| 导航项 | 图标 | 标签 | 路由 | 快捷键 |
|--------|------|------|------|--------|
| 对话 | `chat_bubble` | 对话 | `/chat` | `Ctrl+1` |
| 任务 | `checklist` | 任务 | `/tasks` | `Ctrl+2` |
| 搜索 | `search` | 搜索 | `/search` | `Ctrl+3` |
| 资料 | `folder` | 资料 | `/resources` | `Ctrl+4` |
| 个人中心 | `person` | 个人中心 | (模态对话框) | `Ctrl+,` |

侧边栏宽 260px，轻玻璃背景 + 右侧 1px 分割线。个人中心不参与路由切换，以模态对话框形式弹出。

## 5. 服务层设计

### 5.1 AIService — AI 通信服务

```dart
class AIService {
  /// SSE 流式查询
  Stream<QueryEvent> postQuery(String query, {String? agent, Map<String, dynamic>? extra});

  /// 健康检查
  Future<bool> healthCheck();

  /// 发送审批确认
  Future<void> confirmApproval(String id);

  /// 取消审批
  Future<void> cancelApproval(String id);

  /// 获取可用 Agent 列表
  Future<List<AgentInfo>> getAgents();

  /// 获取可用 Task/Skill 列表
  Future<List<TaskInfo>> getTasks();
}

// QueryEvent 类型扩展
// type: "token" | "step" | "approval_required" | "complete" | "error"
```

### 5.2 ProcessManager — Python 子进程管理

```dart
class ProcessManager {
  Future<void> start();
  Future<void> stop();
  Future<void> waitForReady({Duration timeout});
  Stream<ProcessStatus> get statusStream;
}
```

### 5.3 FileStore — 本地文件管理

```dart
class FileStore {
  Future<List<FileInfo>> listDir(String path);
  Future<String> readFile(String path);
  Future<void> writeFile(String path, String content);
  Future<void> deleteFile(String path);
  Future<StorageStats> getStats();
  Future<void> shareFile(String path);
}
```

### 5.4 ProfileService — 个人配置管理

```dart
class ProfileService {
  /// 教学画像
  Future<TeacherProfile> getProfile();
  Future<void> saveProfile(TeacherProfile profile);

  /// 模型配置
  Future<List<ModelConfig>> getModelConfigs();
  Future<void> saveModelConfig(ModelConfig config);
  Future<void> deleteModelConfig(String id);

  /// 测试模型连接
  Future<TestResult> testModelConnection(ModelConfig config);

  /// 头像
  Future<String?> getAvatarPath();
  Future<void> saveAvatar(String filePath);
}
```

## 6. 状态管理

采用 Riverpod 进行状态管理：

```text
chatProvider        → ChatNotifier        (对话列表 + 消息流 + 审批事件)
taskProvider        → TaskNotifier        (任务定义 + 执行状态 + 历史)
searchProvider      → SearchNotifier      (搜索结果 + 已保存上下文)
resourceProvider    → ResourceNotifier    (文件列表 + 筛选状态)
processProvider     → ProcessNotifier     (Python 后端状态)
profileProvider     → ProfileNotifier     (教学画像 + 模型配置)
approvalProvider    → ApprovalNotifier    (待审批项队列 + 白名单)
```

## 7. 数据持久化

### SQLite 表（客户端）

| 表名 | 用途 |
|------|------|
| `conversations` | 对话会话 (id, title, created_at, updated_at) |
| `messages` | 消息记录 (id, conv_id, role, content, timestamp, metadata) |
| `saved_searches` | 保存的搜索上下文 (id, name, query, results_json, created_at) |
| `task_history` | 任务执行历史 (id, task_type, params, result_path, created_at) |
| `teacher_profile` | 教学画像 (id, style, grade, subject, updated_at) |
| `model_configs` | 模型配置 (id, type, name, url, model_id, api_key_encrypted, is_default, created_at) |
| `approval_whitelist` | 审批白名单 (id, tool_name, pattern, created_at) |
| `settings` | 用户设置 (key, value) |

### 本地文件

```
$APP_DATA/
├── smart_learn.db        ← 客户端 SQLite
├── resources/            ← 用户导入
├── generated/            ← AI 生成
├── search_saves/         ← 搜索保存
└── profile/
    └── avatar.png        ← 用户头像
```

## 8. 项目目录结构

```
code/flutter_app/
├── lib/
│   ├── main.dart
│   ├── app.dart                       ← MaterialApp + 路由 + 主题
│   ├── screens/
│   │   ├── chat/
│   │   │   ├── chat_screen.dart
│   │   │   └── widgets/
│   │   │       ├── message_bubble.dart
│   │   │       ├── chat_input_bar.dart
│   │   │       ├── conversation_list.dart
│   │   │       ├── approval_card.dart          ← 敏感操作审批卡片
│   │   │       └── conversation_toolbar.dart   ← 对话工具栏 (保存/销毁)
│   │   ├── tasks/
│   │   │   ├── task_hub_screen.dart
│   │   │   └── widgets/
│   │   │       └── task_card.dart
│   │   ├── search/
│   │   │   ├── search_screen.dart
│   │   │   └── widgets/
│   │   │       ├── search_result_card.dart
│   │   │       └── saved_context_chip.dart
│   │   └── resources/
│   │       ├── resource_screen.dart
│   │       └── widgets/
│   │           ├── file_table.dart
│   │           └── file_preview.dart
│   ├── dialogs/
│   │   ├── profile_dialog.dart                 ← 个人中心模态框
│   │   ├── teaching_profile_dialog.dart        ← 教学画像编辑
│   │   ├── model_config_dialog.dart            ← 模型配置新增/编辑
│   │   ├── whitelist_dialog.dart               ← 审批白名单管理
│   │   ├── avatar_picker_dialog.dart           ← 头像选择器
│   │   ├── task_form_dialog.dart               ← 任务参数表单
│   │   └── task_progress_dialog.dart           ← 任务执行进度
│   ├── widgets/
│   │   ├── app_sidebar.dart                    ← 侧边栏导航
│   │   ├── main_shell.dart                     ← 主框架 (侧边栏 + 内容区)
│   │   └── glass_card.dart                     ← 通用玻璃卡片
│   ├── services/
│   │   ├── ai_service.dart
│   │   ├── process_manager.dart
│   │   ├── file_store.dart
│   │   └── profile_service.dart                ← 个人配置持久化服务
│   ├── state/
│   │   ├── chat_provider.dart
│   │   ├── task_provider.dart
│   │   ├── search_provider.dart
│   │   ├── resource_provider.dart
│   │   ├── process_provider.dart
│   │   ├── profile_provider.dart               ← 画像 + 密钥状态
│   │   └── approval_provider.dart              ← 审批队列状态
│   ├── models/
│   │   ├── message.dart
│   │   ├── conversation.dart
│   │   ├── task_info.dart
│   │   ├── search_result.dart
│   │   ├── file_info.dart
│   │   ├── teacher_profile.dart                ← 教学画像模型
│   │   ├── model_config.dart                   ← 模型配置模型
│   │   └── approval_request.dart               ← 审批请求模型
│   └── theme/
│       ├── app_theme.dart
│       └── glass_theme.dart
├── assets/
│   ├── icons/
│   └── images/
├── pubspec.yaml
└── doc/
    ├── architecture.md
    ├── ui_design.md
    └── navigation.md
```
