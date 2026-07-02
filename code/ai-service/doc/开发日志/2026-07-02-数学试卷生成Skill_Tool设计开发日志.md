# 2026-07-02 数学试卷生成 Skill/Tool 设计开发日志

## 今日目标

基于 `paper_generation` Skill 当前骨架（仅透传 `generate_document`），设计完整的数学试卷生成方案。聚焦 Skill 编排与 Tool 拆解，将 Agent 调度逻辑合并到现有 `MathAgent` 中，不新增独立 Agent。

## 主要改动

### 1. 数学试卷生成 Skill/Tool 设计文档（新增）

新增文件：

```text
code/ai-service/doc/数学试卷生成Skill_Tool设计文档.md
```

文档内容覆盖：

- **调用链设计**：从 `POST /api/ai/query` 到 OSS 持久化的完整链路，含通用组卷、高考/中考模板、缺参反问、用户确认保存四条分支
- **用户上下文传递**：`context` 扩展 `user_profile_id` 和 `user_info`（年级、强弱知识点、最近学习记录），在 `QueryService` 组装阶段注入
- **Skill 层**：
  - `PaperGenerationSkill` 重写：7 步编排（需求解析 → 题库检索 → 筛选排序 → LLM 补题 → 答案解析 → 试卷组装 → 预览返回）
  - `GaokaoPaperGenerationSkill`（新增）：高考固定模板组卷，跳过需求解析直接读模板
  - `ZhongkaoPaperGenerationSkill`（新增）：中考固定模板组卷
  - 缺参反问机制：知识点/难度/题量任一缺失 → `complete: false` → 中断流程返回 `clarification_questions`
  - `save_paper` 流程：用户确认后才调用 `save_paper` Tool 入库
- **Tool 层**：8 个 Tool（1 个升级 + 7 个新增）：
  - `parse_paper_requirements` — LLM 提取组卷参数 + 缺参检测
  - `get_exam_template` — 读取中考/高考固定模板
  - `query_question_bank` — 题库检索
  - `select_questions` — 算法筛选排序
  - `generate_questions` — LLM 补题
  - `generate_answers` — 答案解析生成
  - `build_paper` — 试卷组装（预览版）
  - `save_paper` — 用户确认后入库（is_sensitive=true）
- **数据模型**：`questions` / `papers` / `exam_templates` 三张表 DDL
- **ToolGuard 安全设计**：`save_paper` 敏感操作授权流程
- **流程图**（第 4 节，7 张 Mermaid 图）：
  - 4.1 全链路数据流转（Sequence Diagram，16 个 participant，11 个步骤）
  - 4.2 意图路由分支（5 条路由）
  - 4.3 参数完整性检查与反问流程
  - 4.4 save_paper 敏感操作授权流程
  - 4.5 数据库写入时序
  - 4.6 context 结构在各层传递
  - 4.7 关键数据结构快照（7 个 JSON 示例）

### 2. 数学试卷生成流程详图（已合并）

原单独文件 `数学试卷生成流程详图.md` 的内容已合并到设计文档第 4 节，独立文件已删除。

### 3. .gitignore 调整

修改文件：

```text
.gitignore
```

`doc/` 目录原本被全局排除。设计文档属于工程文档，需要纳入版本管理。改为只排除：
- `**/doc/开发日志/` — 开发日志视情况提交
- `**/doc/*.png` — 图片不提交

## 设计决策

| 决策 | 原因 |
| --- | --- |
| 不新增 Agent，用 MathAgent 调度 | MathAgent 已有的 `intent_type` 路由模式足够，新增 Agent 只是空壳 |
| 高考/中考用独立 Skill | 固定模板组卷跳过需求解析和筛选策略，逻辑与通用组卷差异大 |
| 预览与保存分离 | 用户可能需要修改后重新生成，自动入库会造成垃圾数据 |
| `save_paper` 标记为敏感操作 | 写入 OSS + DB，需 ToolGuard 授权 |
| 缺参反问而不是默认值 | 教学场景下知识点和难度不能随意脑补，必须用户明确 |

## 待实施

设计文档第 10 节（实施计划）列出了 8 个 Phase，当前处于设计完成阶段，代码实现待后续推进。
