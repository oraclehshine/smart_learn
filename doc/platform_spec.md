## 对象存储与 CDN
-- 对象存储：开发环境使用 MinIO；生产环境采用阿里云 OSS（与 CDN 联动）。

### CDN 分发实现建议
-- 使用阿里云 OSS + 阿里云 CDN（或其他云厂商 CDN）做静态与媒体加速，关键点：
   - 将 HLS 切片（.m3u8/.ts）或 MP4 等媒体文件存储在 OSS，配置 CDN 源站为 OSS Bucket（或使用自建 Nginx/对象存储代理）。
   - 在 OSS 上配置合理的 `Cache-Control` 与对象生命周期，CDN 端设置缓存策略与回源策略以降低回源频率。
   - 使用 HTTPS + CNAME 绑定自定义域名，开启 CDN 的访问控制（Referer 白名单 / Token 签名）保护私有内容。
   - 对于按套餐控制的私有视频，建议采用带签名的临时访问 URL（OSS 签名 URL 或 CDN 鉴权）或在 CDN 加上鉴权层（回源校验或回源凭证）。
   - 缓存失效：当视频更新或下架时，通过 CDN 刷新（Cache Purge）API 清理边缘缓存。
   - 对直播或低延迟场景，使用 WebRTC 或低延迟 HLS（LL-HLS）并配合边缘节点优化，必要时选用支持低延迟的流媒体服务（Ant Media 等）。
## 搜索与推荐
-- 搜索/推荐：使用 PostgreSQL 的向量插件（如 `pgvector`）在主库中保存向量并进行语义检索，元数据检索可继续使用 Elasticsearch（或仅 PostgreSQL 的全文检索视规模而定）。

说明：采用 `pgvector` 的优点是减少额外基础设施运维，便于与现有业务数据库（PostgreSQL）共存；当并发与数据量增长到一定规模时，可再考虑引入专用向量数据库（Milvus/Weaviate）进行扩展。
## 部署与 Docker Compose
-- 部署：首阶段采用单体部署（Docker Compose）方便迭代，后期使用 Docker + Kubernetes（K8s）进行微服务化与弹性扩缩容；Nginx + CDN 做前置代理与静态分发。

### Docker Compose（部署建议）
-- 推荐在 `docker-compose.yml` 中包含以下服务（MVP）：
   - `app`：Java 21 + Spring Boot 单体应用（业务逻辑、认证、管理接口）。
   - `postgres`：PostgreSQL（安装 `pgvector` 扩展），用于主业务数据与向量存储。
   - `redis`：缓存与会话。
   - `kafka`：消息总线（可用 `bitnami/kafka` 或 `confluentinc/cp-kafka` 镜像）。
   - `minio`：开发环境对象存储（S3 接口），生产切换到阿里云 OSS。
   - `nginx`：反向代理与 HLS 静态分发（测试环境）。
   - `ai-service`：Python FastAPI 的 AI 接入端（langraph），作为独立容器并通过 gRPC/HTTP 与 `app` 通信。
   - `worker`：异步任务 worker（用于转码、转写、向量化），可用 Python 或 Java 实现并连接 Kafka。

注意：生产环境中，OSS 与 CDN 将承担绝大部分流量；Docker Compose 仅用于开发与小规模测试，线上请使用 K8s + 云托管服务并配置持久化存储与备份策略。
# 智能化教学视频平台需求与架构说明

## 目标概述
- 提供类 Bilibili 的教学视频平台，重点面向教学场景。用户可以按学科、时间、知识点浏览与推荐视频；支持按订阅套餐控制访问；教师/管理员具备丰富管理功能；系统技术栈可支持高可用、低延迟，初期采用单体部署，后续可拆分为微服务；保留 Python 端 AI 接入切口。

## 核心功能（必备）
1. 视频浏览与推荐
   - 支持按学科（subject）、知识点（knowledge_point）、上传/授课时间筛选与组织。
   - 基于视频元数据与转写文本做语义推荐（向量检索 + 规则过滤）。
2. 套餐/权限管理
   - 视频可被标记为公开/套餐A/套餐B/...；用户订阅后可以访问相应视频库。
   - 支付/订阅记录（MVP 可用简化的购买表代替支付网关）。
3. 角色与管理
   - 管理员：管理学生、教师、套餐、视频目录、下载权限、系统配置。
   - 教师：维护个人信息（学科、授课时间）、上传视频与教案（文件上载/下载）、编辑视频教学大纲与知识点映射。
   - 学生：浏览/播放、下载（若套餐允许）、查看学习记录、订阅套餐。
4. 视频处理与辅助功能
   - 上传后自动转码（HLS/MP4）、生成封面、自动转写（字幕）并生成时间轴章节/知识点索引。
   - 支持视频播放进度记录与断点续播。

## 非功能需求
- 高可用、低延迟、可伸缩。先实现单体（方便迭代），后按能力拆分为微服务（视频处理、检索服务、用户/权限、推荐引擎、AI 服务）。
- 数据一致性与安全：用户与权限必须严格校验；视频对象存储建议使用对象存储（S3 兼容）并结合 CDN 分发。

## 建议技术栈（已更新为业务端/前端/移动端/AI 端指定栈）
- 业务后端（业务端）：Java 21 + Spring Boot 3，持久层使用 PostgreSQL，缓存使用 Redis，异步/流处理使用 Kafka（消息总线）。
- 前端：Vue（用于网页端，采用组件化、路由与状态管理），播放器使用 Video.js 或 HLS.js。
- 移动端：Flutter（跨平台移动应用，复用同一后端 API）。
- AI 端：Python 生态（FastAPI 服务 + langraph 用作对话/链路编排），使用 MCP 与 gRPC 作为服务通信/调度切口；AI workers 可通过 gRPC 或 HTTP 与主业务交互。
- 对象存储：MinIO（开发与本地测试），生产环境可切换到 S3 兼容存储并配合 CDN 分发（降低延迟）。
- 视频处理：FFmpeg（转码）、Opencast/自定义转码流水线（批处理）、Ant Media/Kurento（实时/低延迟直播）。
- 搜索/推荐：向量数据库 Milvus / FAISS（语义检索），Elasticsearch（元数据检索）。
- 异步/队列：Kafka（主消息总线，事件流与日志），配合专用 worker（Python 或 Java）处理转码、转写、索引任务。
- 部署：首阶段采用单体部署（Docker Compose）方便迭代，后期使用 Docker + Kubernetes（K8s）进行微服务化与弹性扩缩容；Nginx + CDN 做前置代理与静态分发。

说明：以上栈中，业务端采用 Java/SpringBoot 满足企业级稳定性与生态；AI 端保留 Python 快速实验与模型接入能力，使用 `langraph` 与 `FastAPI` 管理模型编排和在线服务，通过 `gRPC`/MCP 与 Java 服务安全高效通信。

## 数据模型概要（示例表）
- users(id, username, email, role{admin,teacher,student}, password_hash, created_at)
- teachers(id, user_id, subjects[], availability_schedule, bio, attachments...)
- videos(id, title, description, subject_id, teacher_id, uploaded_at, duration, status, access_level, storage_path, hls_path)
- knowledge_points(id, title, description)
- video_knowledge(video_id, knowledge_point_id, start_time, end_time)
- packages(id, name, description, price, allowed_access_tags)
- subscriptions(id, user_id, package_id, start_at, end_at, status)
- transcripts(id, video_id, language, text, segments_json)
- embeddings(id, video_id, segment_id, vector)

## API 设计（关键接口示例）
- `GET /api/videos?subject=&knowledge=&from=&to=&package=` — 列表与筛选（支持分页、排序）
- `GET /api/videos/{id}` — 视频详情（含章节、知识点、转写）
- `POST /api/videos` — 上传视频（教师/管理员）→ 返回任务 id
- `GET /api/videos/{id}/stream` — 播放（返回 HLS/MP4 地址，校验订阅）
- `POST /api/users/{id}/subscribe` — 订阅套餐（付款后激活）
- `GET /api/recommendations?user_id=&video_id=` — 推荐（语义 + 协同 / 规则）
- 管理接口：用户管理、套餐管理、下载权限、上传教案等（RESTful 管理端）

## 推荐引擎与 AI 接入点
1. 转写服务：上传触发 Celery 任务，用 Whisper 或私有转写服务生成字幕与时间戳，存入 `transcripts` 表；同时生成分段文本用于向量化。
2. 向量化与检索：对每个文本段生成 embedding（可在 Python 端使用 Transformers），向量写入 Milvus/FAISS，检索服务对接后端 API 提供语义搜索与推荐。
3. 知识点自动标注（可选）：用检索 + 少量规则或分类模型，将视频文本段映射到 `knowledge_points`。
4. 推荐策略：融合访问日志（协同过滤）、语义相似度（向量检索）、学科优先（元数据过滤）、套餐限制。
5. AI 接入切口：后端暴露 REST/gRPC 接口供 Python 服务调用，或直接在后端（若用 FastAPI）内嵌 Python 模型；建议将耗时任务放入异步队列并由 Python worker 处理。

## 单体到微服务迁移建议
1. MVP 单体实现（最快路径）：
   - FastAPI（或 Django）承载全部业务 + Celery worker 处理异步任务。
   - 本地或 MinIO 存储视频，Nginx 提供静态/代理，使用 HLS 播放。
2. 拆分阶段：
   - 将视频处理（转码/转写）拆为独立服务/Worker；
   - 将检索（向量 DB）、推荐引擎、用户/权限服务分离；
   - 使用消息队列连接服务，Kubernetes 做弹性扩缩容。

## MVP 路线（迭代建议）
1. 第 0 周（准备）：确定最小功能集、搭建开发环境（Docker Compose）。
2. 周 1–2：实现单体应用基础
   - 用户/认证、视频上传（存储）、视频播放页面（Video.js）、教师上传教案。
3. 周 3–4：引入转码/转写与索引
   - FFmpeg 转码、Whisper 转写、简单向量化（小模型或 API），实现按知识点/学科检索。
4. 周 5–6：实现套餐与权限控制、推荐 API
5. 后续：上线测试、拆分服务、引入 CDN 与 K8s

## 运维与性能要点
- 使用 CDN 分发 HLS/MP4，减少源站流量并降低延迟。
- 缓存热视频（Redis + CDN）和元数据（Elasticsearch）以加速检索。
- 视频转码/转写采用并行 worker，并限制每台机器并发任务数以防过载。
- 指标监控：带宽、延迟、错误率、队列长度、转码延迟。

## 下一步建议（请选择）
1. 我帮你把上述文档补全成 README 风格并将关键 API 与 ER 图补充到 `doc`。 
2. 我直接在仓库内 scaffold 一个最小 MVP（React + FastAPI），并部署为 Docker Compose 示例。
3. 我先抓取并评估 `Opencast`、`Streama`、`Video.js` 的 README，判断哪些模块可以直接复用。

请告诉我你要我优先做哪一项，我会继续执行并更新 `doc` 与待办状态。

## AI Agent 能力（教师 Agent 与推荐）

### 总览
- AI Agent 作为独立服务（Python + FastAPI + langraph），通过 gRPC/HTTP 与业务端（Java/SpringBoot）交互，为教师与学生提供智能化能力：视频推荐、教学建议、试卷/教案生成、交互式 Agent 控制与 skills 管理。

### 核心能力
1. 视频推荐
   - 输入：用户学习历史、视频元数据、转写文本、知识点标签、学生套餐/权限。
   - 输出：按学科/知识点/时间排序的个性化推荐列表（含推荐理由与相似度分数）。
   - 实现要点：使用 `pgvector` 存储文本段 embedding；检索时先做元数据过滤（学科、套餐），再做向量相似度排序；融合协同过滤信号（访问日志）。
2. 教师聊天 Agent 页面
   - 功能：自然语言交互窗，教师可询问或指令式生成教学计划、PPT/PDF 教案、试卷、题目训练、知识点视频推荐等。
   - 内嵌能力：自动读取指定班级/学生的学习薄弱点、测试结果与学习记录，生成未来一周教学计划（含每日学习详情、推荐视频、练习题）。
   - 教案生成：根据教师上传的草案或指令生成精美 PPT（可输出为 PPTX 与 PDF），支持多轮修改与风格参数（模板、篇幅、重难点强调）。
   - 试卷生成功能：按题型、难度、题量、分值生成类高考试卷，提供参考答案与知识点映射，支持自动组卷与题库抽题。
3. 自动化 skills 管理（Codex 式能力）
   - 能力：根据用户指令自动生成或安装自定义 skills（小型自动化脚本/技能模块），并在受控沙箱中测试与部署。
   - 实现建议：将 skill 代码生成逻辑封装在 AI 端，生成后通过审核/签名流程再允许安装到运行时（避免未授权代码注入）。

### 接口与数据流
- Teacher UI -> 后端（SpringBoot）-> 调用 AI Agent (`/ai/recommend`, `/ai/teacher-agent/chat`, `/ai/generate/ppt`, `/ai/generate/exam`)。
- AI Agent 从 PostgreSQL/Redis/日志系统读取必要数据（学习记录、成绩、转写），并写回生成产物的元数据与任务状态。
- 长耗时任务（PPT 生成、试卷生成、PPT→PDF 渲染）通过 Kafka 发布任务，AI worker 异步处理并把结果存储到对象存储（MinIO/OSS），完成后通知业务端回调。

### 模型与实现建议
- 转写与分段：Whisper 或私有转写，分段后生成 embedding（可用 sentence-transformers）。
- 生成模型：部署开源 LLM（如 Llama 家族或开源大模型），或接入私有/托管 LLM；langraph 用于任务/链路编排。
- 向量化：使用 sentence-transformers 生成 embedding 写入 `pgvector`；检索时使用 ANN（近邻）配置以满足性能需求。
- 文档/PPT 生成：使用模板引擎+LLM 文本生成，再结合 `python-pptx` 生成 PPTX，使用 headless LibreOffice 或 wkhtmltopdf 导出 PDF。

### 权限与安全
- 教师 Agent 能访问学生学习数据，需在业务端做严格鉴权与审计（RBAC）；AI 端仅在通过后端验证的上下文内执行。
- 生成与技能安装需有审核流程（管理员批准或沙箱自动化测试通过）以防滥用或恶意代码注入。

### 运行与扩展
- 部署：AI Agent 作为单独容器组（`ai-service`）在 Docker Compose 中运行；扩展时独立为可伸缩服务并接入 GPU 节点。
- 日志与监控：记录所有生成任务的输入/输出（脱敏存储），监控模型延迟、任务队列长度与错误率。

## 下一步（建议）
1. 我可以在仓库中 scaffold 一个基础 `ai-service`（FastAPI + langraph 示例），并添加生成 PPT/试卷的示例端点与异步任务流（Kafka 示例）。
2. 或者我先抓取并分析 `Opencast`、`Streama`、`Video.js` 的 README，判断哪些模块能复用。

请回复你要我先做哪一项，我将继续。
