# Smart Learn Desktop — 导航与路由设计

## 1. 路由总览

### 1.1 路由表

```
/                          → 启动页 (Splash) → 自动跳 /chat
/chat                      → 主页面 (AI 对话)
/chat/:conversationId      → 特定对话
/tasks                     → 任务中心
/tasks/:taskType/execute   → 任务执行 (模态对话框)
/search                    → 搜索页面
/search/saved/:contextId   → 已保存搜索上下文详情
/resources                 → 资料管理页面
/resources/preview/:path   → 文件预览
```

个人中心（教学画像 / 模型配置 / 白名单 / 设置）以**模态对话框**形式呈现，不占用独立路由。

### 1.2 导航拓扑

```text
                         ┌─────────────┐
                         │   Splash    │
                         │  (启动页)    │
                         └──────┬──────┘
                                │ 检查后端 + 初始化
                                ▼
              ┌─────────────────────────────────────┐
              │            Main Shell                │
              │  ┌──────────┐  ┌──────────────────┐ │
              │  │  侧边栏   │  │    内容区域       │ │
              │  │          │  │                  │ │
              │  │ 💬 对话  │  │  /chat           │ │
              │  │ 📋 任务  │  │  /tasks          │ │
              │  │ 🔍 搜索  │  │  /search         │ │
              │  │ 📁 资料  │  │  /resources      │ │
              │  │ ──────── │  │                  │ │
              │  │ 👤 个人  │  │                  │ │
              │  └──────────┘  └──────────────────┘ │
              └─────────────────────────────────────┘
```

- **侧边栏**: 260px 固定宽，始终可见，点击切换内容区域
- **内容区域**: 根据侧边栏选中项渲染对应页面
- **个人中心**: 点击侧边栏底部 👤 → 弹出模态对话框，不切换路由

## 2. 侧边栏导航

### 2.1 导航栈模型

桌面端采用侧边栏切换 + 内容区独立状态保持：

```text
侧边栏                     内容区 (各页面独立维护状态)
─────────────────          ─────────────────────────────
💬 对话 (选中)              /chat
                             │→ /chat/:id (切换对话)
                             │→ 审批卡片 (内联)
                             │→ 对话列表 (左侧第二栏)

📋 任务                     /tasks
                             │→ 任务执行对话框 (模态)
                             │→ 任务历史抽屉

🔍 搜索                     /search
                             │→ /search/saved/:id
                             │→ 网页预览 (WebView)

📁 资料                     /resources
                             │→ /resources/preview
                             │→ 文件详情侧边栏

👤 个人中心                  (模态对话框，不占路由)
                             │→ 教学画像编辑
                             │→ 模型配置展开/新增
                             │→ 白名单管理
```

### 2.2 侧边栏切换行为

| 行为 | 描述 |
|------|------|
| **点击导航项** | 内容区切换到目标页面，保持各页面内部状态 |
| **快捷键切换** | `Ctrl+1–4` 分别切换对话/任务/搜索/资料 |
| **页面状态** | 切换导航不销毁已离开页面的内部状态（如滚动位置、展开项） |
| **窗口缩放** | < 1024px 时侧边栏缩为 64px 图标模式，hover 展开 |

## 3. 路由详细设计

### 3.1 `/` — 启动页 (SplashScreen)

```text
┌──────────────────────────────────────────┐
│                                          │
│              🧠                          │
│                                          │
│          Smart Learn                     │
│          AI 数学教学助手                   │
│                                          │
│       ⟳ 正在连接 AI 引擎...              │
│                                          │
└──────────────────────────────────────────┘

逻辑：
1. ProcessManager.start() 启动 Python 后端
2. 轮询 GET /health 直到返回 200
3. 初始化 SQLite、加载设置
4. 导航到 /chat (replace，不可返回)
```

### 3.2 `/chat` — 对话页 (ChatScreen)

**桌面端三栏布局**:

```
┌─ 侧边栏 ─┬─ 对话列表栏 ─┬─ 聊天区 ────────────────────┐
│          │              │  顶部工具栏 [💾][🗑][⛶][👤] │
│          │  📁 对话 1    │  ────────────────────────── │
│          │  📁 对话 2    │                             │
│          │  📁 对话 3    │  消息列表                    │
│          │              │  ┌─ AI 消息                 │
│          │  [+ 新对话]   │  ├─ ⚠️ 审批卡片 (内联)      │
│          │              │  ├─ 用户消息                 │
│          │              │  └─ AI 消息 (流式...)       │
│          │              │                             │
│          │              │  ────────────────────────── │
│          │              │  输入框                      │
└──────────┴──────────────┴─────────────────────────────┘
```

**导航结构**:
```
ChatArea
├── ConversationListPanel    ← 对话列表 (左侧第二栏, 280px, 可拖拽调整)
├── ChatPanel(:id)           ← 对话详情 (右侧主区域)
├── AgentSelectorDialog      ← Agent 选择器 (模态对话框)
└── FilePreviewDialog        ← 文件预览 (模态对话框)
```

**入口参数**:

| 参数 | 类型 | 说明 |
|------|------|------|
| `conversationId` | String? | 对话 ID，为空则创建新对话 |
| `initialQuery` | String? | 从搜索页或任务页跳转时携带的初始问题 |

**内部导航**:
- 对话列表点击 → 切换当前对话 (更新 conversationId 参数)
- 点击发送 → Agent 选择器 (下拉菜单或对话框)
- 点击消息附件 → 文件预览 (模态对话框)
- 从搜索/任务跳入 → 携带 `extra_context` 参数
- 审批卡片内联于消息流中，不产生导航跳转

### 3.3 `/tasks` — 任务中心 (TaskHubScreen)

**导航结构**:
```
TaskArea
├── TaskHubPanel              ← 任务卡片网格 (2–3列)
├── TaskFormDialog(:type)     ← 任务参数表单 (模态对话框)
├── TaskProgressDialog        ← 执行进度 + 结果 (模态对话框)
└── TaskHistoryDrawer         ← 历史记录 (右侧抽屉)
```

**任务到表单的参数映射**:

| 任务 | 表单字段 |
|------|---------|
| 教案生成 | 知识点(必填)、课时数、年级、教学目标(选填) |
| PPT 生成 | 知识点(必填)、页数范围、风格(简约/课堂/正式) |
| 错题分析 | 试卷图片(选择文件) 或 手动输入题目文本 |
| 知识助手 | 知识点名称(必填) |
| 试卷组卷 | 题型勾选、题量分配、难度分布、知识点范围 |

**任务执行流程**:
```
TaskHubPanel (点击任务卡片)
  → TaskFormDialog (填写参数)
  → 确认执行
  → TaskProgressDialog (SSE 进度流)
  → 完成 / 失败
  → 结果预览 + [保存] [分享] [在对话中讨论]
```

### 3.4 `/search` — 搜索页 (SearchScreen)

**导航结构**:
```
SearchArea
├── SearchPanel               ← 搜索主页 (搜索栏 + 结果网格)
├── SavedContextPanel(:id)    ← 已保存上下文详情
├── WebPreviewDialog(:url)    ← WebView 预览 (模态对话框)
└── SearchHistoryPopover      ← 搜索历史 (下拉弹出)
```

**搜索上下文管理**:
- 每次搜索 → 选择结果 → 保存时输入名称 → 写入 `saved_searches` 表
- 已保存的上下文在对话页可通过 `@contextName` 引用
- 上下文可编辑（增删结果）、可重命名、可删除

### 3.5 `/resources` — 资料管理 (ResourceScreen)

**导航结构**:
```
ResourceArea
├── ResourcePanel             ← 文件表格 (列表/网格双视图)
├── FilePreviewPanel(:path)   ← 文件预览 (右侧分栏或新窗口)
├── FileDetailPopover         ← 文件信息 + 操作菜单 (右键菜单)
└── StorageStatsPanel         ← 存储统计详情
```

**文件操作**:
- 双击 → 预览（Markdown 渲染 / 图片 / PDF）
- 右键 → 操作菜单（预览 / 重命名 / 删除 / 导出 / 分享）
- 筛选 → 类型 Chips + 搜索框 + 表头排序
- 视图切换 → 列表 / 网格图标按钮
- 拖拽文件到对话页 → 作为上下文引用

### 3.6 个人中心 (模态对话框)

**入口**: 侧边栏底部 👤 按钮 或 快捷键 `Ctrl+,`

```
┌ 个人中心 ───────────────────────────────────────────┐
│                                              [✕]   │
│  ────────────────────────────────────────────────── │
│                                                     │
│         ┌──────────┐                                │
│         │   🧑‍🏫    │  ← 点击更换头像                   │
│         └──────────┘                                │
│         张老师 / zhang@school.edu                    │
│  ────────────────────────────────────────────────── │
│  教学画像 [编辑]                                     │
│  ────────────────────────────────────────────────── │
│  模型配置                                           │
│  ⚙ 默认模型  gpt-5.4-mini  ✓          [展开 ▾]      │
│  🎨 生图模型  gpt-image-2   ✓          [展开 ▾]      │
│  [+ 添加新模型]                                      │
│  ────────────────────────────────────────────────── │
│  审批白名单 [管理]                                    │
│  ────────────────────────────────────────────────── │
│  应用设置: 主题 [跟随系统 ▼]  后端端口 [8001]         │
└─────────────────────────────────────────────────────┘
```

子级操作均以模态对话框呈现：
- 教学画像编辑 → `TeachingProfileDialog`
- 模型配置新增/编辑 → `ModelConfigDialog`
- 白名单管理 → `WhitelistDialog`
- 头像选择 → `AvatarPickerDialog`

## 4. 跨页面跳转

### 4.1 跳转矩阵

```
源 \ 目标      /chat     /tasks    /search   /resources   个人中心
─────────────────────────────────────────────────────────────────
/chat            -       侧边栏    侧边栏     侧边栏       侧边栏👤
/tasks         侧边栏      -       侧边栏     侧边栏       侧边栏👤
/search        侧边栏    侧边栏      -        侧边栏       侧边栏👤
/resources     侧边栏    侧边栏    侧边栏       -          侧边栏👤
```

所有页面切换通过侧边栏点击或快捷键 (`Ctrl+1–4`) 完成。

### 4.2 关键跳转场景

**场景 1: 搜索 → 对话**
```
用户搜索"二次函数" → 选择 3 条结果 → 保存为"二次函数备课"
  → 点击侧边栏「对话」或 Ctrl+1
  → 输入框提示"引用「二次函数备课」上下文"
  → 输入问题 → 携带 extra_context 发送
```

**场景 2: 任务 → 对话**
```
用户执行"知识助手"任务 → 生成学习文档
  → 在结果对话框点击 [在对话中讨论]
  → 自动切换到 /chat (新对话)，携带 initialQuery + 生成文档路径
  → 主 Agent 加载文档上下文，等待用户提问
```

**场景 3: 对话 → 资料**
```
用户在对话中收到 AI 生成的学习文档
  → 消息右下角 [保存到资料]
  → 自动写入 generated/documents/
  → Toast 提示 "已保存" + [查看] 按钮 → 切换到资料页并定位文件
```

## 5. 快捷键系统

| 快捷键 | 作用域 | 功能 |
|--------|--------|------|
| `Ctrl+1` | 全局 | 切换到对话页 |
| `Ctrl+2` | 全局 | 切换到任务中心 |
| `Ctrl+3` | 全局 | 切换到搜索页 |
| `Ctrl+4` | 全局 | 切换到资料管理 |
| `Ctrl+N` | 对话 | 新建对话 |
| `Ctrl+S` | 对话 | 保存当前对话 |
| `Ctrl+D` | 对话 | 删除当前对话 |
| `Ctrl+,` | 全局 | 打开个人中心对话框 |
| `Ctrl+K` | 全局 | 聚焦搜索栏 |
| `F11` | 全局 | 全屏模式 |
| `Escape` | 全局 | 关闭当前对话框 / 取消操作 |

## 6. 路由守卫

| 条件 | 行为 |
|------|------|
| 后端未就绪 | 所有路由重定向到 `/` (Splash) |
| 后端崩溃 | 内容区显示错误页面 + [重启后端] 按钮 |
| 首次启动 | Splash 显示引导动画 |

## 7. Flutter 路由实现

### 7.1 路由框架

使用 `go_router` 包实现声明式路由。桌面端不使用 ShellRoute 的底部导航，而是自建侧边栏框架：

```dart
final goRouter = GoRouter(
  initialLocation: '/',
  routes: [
    GoRoute(path: '/', builder: (_, __) => const SplashScreen()),
    GoRoute(
      path: '/chat',
      builder: (_, __) => const ChatScreen(),
      routes: [
        GoRoute(
          path: ':conversationId',
          builder: (_, state) => ChatScreen(
            conversationId: state.pathParameters['conversationId'],
          ),
        ),
      ],
    ),
    GoRoute(
      path: '/tasks',
      builder: (_, __) => const TaskHubScreen(),
    ),
    GoRoute(
      path: '/search',
      builder: (_, __) => const SearchScreen(),
      routes: [
        GoRoute(
          path: 'saved/:contextId',
          builder: (_, state) => SavedContextScreen(
            contextId: state.pathParameters['contextId']!,
          ),
        ),
      ],
    ),
    GoRoute(
      path: '/resources',
      builder: (_, __) => const ResourceScreen(),
      routes: [
        GoRoute(
          path: 'preview/:encodedPath',
          builder: (_, state) => FilePreviewScreen(
            path: Uri.decodeComponent(state.pathParameters['encodedPath']!),
          ),
        ),
      ],
    ),
  ],
);
```

### 7.2 侧边栏框架

不使用 Flutter 的 `ShellRoute`，而是自定义 `MainShell` widget：

```dart
class MainShell extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return Row(
      children: [
        const AppSidebar(width: 260),    // 固定侧边栏
        Expanded(
          child: Column(
            children: [
              // 顶部工具栏 (各页面自定义)
              Expanded(
                child: child,             // GoRouter 渲染的当前页面
              ),
            ],
          ),
        ),
      ],
    );
  }
}
```

### 7.3 页面状态保持

- 侧边栏切换时内容区域通过 `IndexedStack` 保持各页面状态
- 对话页内部三栏布局状态独立管理
- 任务执行对话框以 `showDialog` 方式弹出，不进入路由栈

### 7.4 过渡动画

```dart
// 侧边栏切换: 200ms 淡入淡出
// 模态对话框: 200ms 淡入 + 缩放 0.95→1
// 抽屉滑出: 250ms 从右滑入
// 弹出菜单: 150ms 淡入 + 下移 4px
```
