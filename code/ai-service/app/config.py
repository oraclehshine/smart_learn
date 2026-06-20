from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """应用配置。

    所有环境变量集中在这里读取，避免在业务代码中散落 os.getenv。
    env_prefix="AI_SERVICE_" 表示环境变量名应以 AI_SERVICE_ 开头，
    例如 AI_SERVICE_DATABASE_URL。
    """

    # 数据库连接地址从 .env 或系统环境变量读取。
    # 这里保留一个不含真实密码的本地占位默认值，真实密码只写在本地 .env 中。
    database_url: str = "postgresql://postgres:postgres@127.0.0.1:5432/smartlearn"

    # 意图识别小模型名称，当前用于日志记录和配置占位。
    intent_model_name: str = "intent-router-small"

    # 敏感操作默认授权等待时间。
    approval_timeout_seconds: int = 300

    # 日志默认保留三天，对应数据库规范文档。
    log_retention_days: int = 3

    # OSS 配置占位。正文内容放 OSS，数据库只保存索引。
    oss_bucket: str | None = None
    oss_endpoint: str | None = None

    # Tavily Web Search 配置。
    # 注意：API Key 属于敏感信息，不应硬编码到源码或提交到仓库。
    # 本地运行时请通过环境变量 AI_SERVICE_TAVILY_API_KEY 注入。
    tavily_api_key: str | None = None
    tavily_search_url: str = "https://api.tavily.com/search"

    # LLM 配置。
    # 当前项目计划使用 OpenCode Go 计划中的 deepseeek-ve-pro。
    # API Key 必须通过 AI_SERVICE_LLM_API_KEY 注入，不能写入源码。
    # Base URL 由实际平台提供，要求兼容 OpenAI Chat Completions 风格接口。
    llm_api_key: str | None = None
    llm_model: str = "deepseeek-ve-pro"
    llm_base_url: str | None = None
    llm_timeout_seconds: int = 60

    # 第三方 MCP Server 客户端总开关。默认关闭，避免普通本地启动意外执行外部进程
    # 或访问远程服务；启用后仍需通过 YAML 中每个 Server 的独立开关和 Tool 白名单。
    mcp_enabled: bool = False

    # MCP Server 清单路径。相对路径以 ai-service 项目根目录解析，方便从不同工作目录启动。
    mcp_config_path: str = "config/mcp_servers.local.yaml"

    # 全局连接与调用默认值，为后续支持 Server 级缺省配置预留。目前每个 Server
    # 仍可在 YAML 中声明更严格的 timeout_seconds。
    mcp_connect_timeout_seconds: int = 10
    mcp_call_timeout_seconds: int = 30

    # 单次外部 Tool 响应上限，防止大文件或网页内容挤占 Agent 上下文和日志存储。
    mcp_max_response_bytes: int = 2_097_152

    # 真实 MCP 集成测试需要启动 npx 子进程，默认不随普通单元测试执行。
    run_mcp_integration_tests: bool = False

    # extra="ignore" 允许同一 .env 存放其他组件变量；未知变量不会导致配置加载失败。
    model_config = SettingsConfigDict(env_file=".env", env_prefix="AI_SERVICE_", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    # 使用缓存避免每次请求都重新解析环境变量。
    return Settings()
