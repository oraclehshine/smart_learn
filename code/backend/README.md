# backend

业务端（Java 21 + Spring Boot 3）

目录结构建议：
- src/main/java  - 主应用代码（Spring Boot）
- src/main/resources - 配置（application.yml）
- docker - Dockerfile 与容器相关配置
- scripts - 启动脚本、DB 初始化脚本

主要职责：用户认证、权限、视频元数据管理、播放鉴权、订阅与计费逻辑、调用 AI Agent。

快速构建与运行（开发）：

1. 构建 jar：

```bash
mvn -f code/backend clean package -DskipTests
```

2. 使用 Docker Compose 启动（在 `code` 目录）：

```bash
docker compose up --build
```

示例 API：`GET /api/videos` 返回示例视频列表。