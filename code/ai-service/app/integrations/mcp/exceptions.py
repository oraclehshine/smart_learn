class McpIntegrationError(Exception):
    """MCP 集成异常基类。

    ``code`` 会被 McpToolAdapter 写入 ToolError.code。上层只依赖稳定错误码，
    不需要识别 SDK、HTTP 客户端或子进程抛出的具体异常类型。
    """

    code = "MCP_INTEGRATION_ERROR"


class McpConfigurationError(McpIntegrationError):
    """MCP YAML 缺字段、字段冲突或值不合法。"""

    code = "MCP_CONFIGURATION_ERROR"


class McpServerUnavailableError(McpIntegrationError):
    """Server 无法启动、无法连接、初始化失败或会话意外关闭。"""

    code = "MCP_SERVER_UNAVAILABLE"


class McpToolNotAllowedError(McpIntegrationError):
    """Tool 未进入本地白名单，或被配置明确禁止。"""

    code = "MCP_TOOL_NOT_ALLOWED"


class McpToolNotFoundError(McpIntegrationError):
    """Tool 描述指向了不存在的 Server 或已失效的 Tool。"""

    code = "MCP_TOOL_NOT_FOUND"


class McpCallTimeoutError(McpIntegrationError):
    """MCP 调用超过本地允许的等待时间。"""

    code = "MCP_CALL_TIMEOUT"


class McpResponseTooLargeError(McpIntegrationError):
    """保留给需要直接拒绝超大响应的场景；当前映射器默认执行截断。"""

    code = "MCP_RESPONSE_TOO_LARGE"
