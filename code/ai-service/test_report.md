# MathAgent 知识回答助手 — 完整流程测试报告

**测试查询**: `不等式有几种形式`  
**测试时间**: 2026-07-07  
**测试环境**: Windows 11, Python FastAPI, SQLite, Tavily API

---

## 一、流程概览

```
用户输入: "不等式有几种形式"
    │
    ▼
MathAgent.run()
    │ intent_type 非 math_lesson_plan / math_paper_generation
    │ → 走 math_knowledge_websearch skill
    ▼
MathKnowledgeWebSearchSkill.execute()
    │
    ├─ Step 1: knowledge_retrieval ──→ 本地 RAG (data/knowledge/*.md)
    │   └─ 命中: 03.不等式.md, 12.导数.md, 10.解析几何.md 等
    │
    ├─ Step 2: web_search × 3 ──────→ Tavily 搜索
    │   ├─ 概念: "高中数学 不等式 类型 形式 分类"
    │   ├─ 视频: "site:bilibili.com 不等式有几种形式 数学 讲解"
    │   └─ 习题: "不等式有几种形式 数学 例题 练习题 解析"
    │
    ├─ Step 3: mermaid_mindmap ──────→ LLM 生成思维导图 (当前 API 不可用, 降级)
    │
    ├─ Step 4: 组装 Markdown 草稿
    │
    └─ Step 5: generate_document ────→ LLM 总结 (降级使用草稿原文)
```

---

## 二、各步骤实测结果

### Step 1: 本地知识库 RAG 检索

| 指标 | 值 |
|---|---|
| 知识库文档总数 | 20 |
| 检索模式 | `context` (RAG 文本) |
| RAG 上下文长度 | **4004 字符** |
| 关联文档数 | 3 |

**命中文档排行** (按相关性):

| 排名 | 文件 | 内容主题 |
|---|---|---|
| 1 | `03.不等式.md` | Cauchy-Schwarz 不等式、不等式基本性质 |
| 2 | `12.导数.md` | 构造函数法、极值点偏移（含不等式证明） |
| 3 | `10.解析几何.md` | 解析几何中的不等式应用 |

**RAG 上下文包含的关键知识点**:
- 构造函数 4 种模型（$f'(x)>k$、$xf'(x)\pm nf(x)>0$、指数型、对数型）
- 极值点偏移 4 种题型 + 3 种解法（差值代换、比值代换、对称差函数）
- 对均不等式：$\sqrt{x_1x_2}<\frac{x_1-x_2}{\ln x_1-\ln x_2}<\frac{x_1+x_2}{2}$
- 2021 新高考 I 卷 T22 真题完整解析
- Cauchy-Schwarz 不等式（向量法与代数法两种证明）

### Step 2: 网络搜索补充 (Tavily)

| 搜索类型 | 成功 | 结果数 | 摘要 |
|---|---|---|---|
| 概念讲解 | ✔ | 5 | 不等式 4 种基本形式，绝对值/条件不等式 |
| Bilibili 视频 | ✔ | 5 | 基本不等式 20 种题型、均值不等式、Hardy 不等式 |
| 题目练习 | ✔ | 5 | Jensen 不等式、AM-GM、高考真题 |

### Step 3: Mermaid 思维导图

| 状态 | 说明 |
|---|---|
| ❌ 降级 | LLM API (`yunwu.ai`) 返回 HTML 页面而非 JSON |
| 降级行为 | skill 继续执行，不阻断流程 |
| 解决方案 | 更新 `.env` 中 `AI_SERVICE_LLM_BASE_URL` 为可用端点 |

### Step 4: 最终输出

| 指标 | 值 |
|---|---|
| 输出 Markdown 长度 | **17,025 字符** |
| 文档章节数 | 7 个一级章节 |
| 包含 RAG 内容 | ✔ 极值点偏移真题 + 构造函数表 |
| 包含网络资料 | ✔ 5 概念 + 5 视频 + 5 习题链接 |
| 包含学习建议 | ✔ |

---

## 三、输出文档结构

```
# 不等式有几种形式 知识点学习文档
├── 1. 概述
├── 2. 本地知识库（RAG）
│   ├── 构造函数（4 种模型表格）
│   ├── 极值点偏移（真题 + 4 种解法详解）
│   └── Cauchy-Schwarz 不等式
├── 4. 网络资源 — 概念讲解 (百度百科/维基/知乎)
├── 5. 网络资源 — 视频推荐 (Bilibili 5 个)
├── 6. 网络资源 — 题目练习 (含 PDF 真题)
└── 7. 学习建议
```

> 注: 章节 3（思维导图）因 LLM API 不可用而跳过，编号自动调整。

---

## 四、注册工具清单

| 工具名 | 类型 | 状态 |
|---|---|---|
| `knowledge_retrieval` | 本地 RAG 检索 | ✔ 正常 |
| `web_search` | Tavily 网络搜索 | ✔ 正常 |
| `mermaid_mindmap` | LLM 思维导图 | ⚠ 需有效 LLM |
| `generate_document` | LLM 文档生成 | ⚠ 需有效 LLM |
| `get_content_asset` | 内容资产读取 | ✔ 正常 |
| `update_user_profile` | 用户画像更新 | ✔ 正常 |

---

## 五、结论

1. **RAG 检索通路正常** — 本地 20 个 .md 知识文件正确加载，中文分词搜索有效命中目标文档
2. **Web 搜索补充正常** — Tavily API 成功返回概念、视频、习题三类结果
3. **降级策略有效** — LLM 不可用时 skill 不会崩溃，返回草稿原文作为最终输出
4. **Mermaid 工具就绪** — 代码完整，更换 LLM 端点后即可生成思维导图
5. **完整输出文件**: [test_output_inequality.md](test_output_inequality.md) (17 KB)
