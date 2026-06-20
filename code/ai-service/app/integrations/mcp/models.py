from typing import Literal
from urllib.parse import urlparse

from pydantic import BaseModel, Field, model_validator

# 当前只允许两种传输，避免配置文件写入 SDK 不支持的任意字符串。
# stdio 用于本地子进程，streamable_http 用于固定的远程 HTTPS Server。
McpTransport = Literal["stdio", "streamable_http"]

# 风险等级由 ai-service 本地配置决定，不能直接相信第三方 Tool 的描述文字。
# ToolGuard 会根据风险等级决定直接执行、进入授权等待或拒绝。
McpRiskLevel = Literal[
    "read_only",
    "external_network",
    "write_limited",
    "sensitive_write",
    "process_control",
]


class McpServerConfig(BaseModel):
    """单个第三方 MCP Server 的启动、权限和资源限制配置。

    ``stdio`` Server 使用 command、args、cwd 和 env_names；
    ``streamable_http`` Server 使用 url。allowed_tools 与 denied_tools 构成本地
    白名单，Tool 是否敏感由 tool_risk_levels 决定。

    配置中只保存允许传递的环境变量名称，不保存 API Key 或数据库密码本身。
    Secret 由 McpClient 在启动子进程前从系统环境和项目 .env 中按名称提取。
    """

    # 名称会进入本地 Tool 名称 mcp.{server}.{tool}，因此限制为安全的 ASCII 标识符。
    name: str = Field(pattern=r"^[a-z][a-z0-9_-]*$")

    # Server 自身开关。它还受到 Settings.mcp_enabled 总开关控制。
    enabled: bool = False
    transport: McpTransport

    # stdio 专用字段。args 按数组传递，不经过 shell 字符串拼接。
    command: str | None = None
    args: list[str] = Field(default_factory=list)
    cwd: str | None = None

    # Streamable HTTP 专用字段，目前只接受非回环 HTTPS 地址。
    url: str | None = None

    # 仅这些额外环境变量可以交给第三方子进程。
    env_names: list[str] = Field(default_factory=list)

    # denied_tools 的优先级高于 allowed_tools；allowed_tools 为空表示不限制 Tool 名称。
    # 生产配置应始终显式填写白名单，避免第三方升级后新增 Tool 被自动发现并注册。
    allowed_tools: list[str] = Field(default_factory=list)
    denied_tools: list[str] = Field(default_factory=list)

    # 没有单独标注的 Tool 默认按敏感写操作处理，防止第三方升级后新增 Tool 被自动放行。
    tool_risk_levels: dict[str, McpRiskLevel] = Field(default_factory=dict)
    default_risk_level: McpRiskLevel = "sensitive_write"

    # 限制单次调用时间和可进入 Agent 上下文的数据量。
    timeout_seconds: int = Field(default=30, ge=1, le=300)
    max_response_bytes: int = Field(default=2_097_152, ge=1024, le=20_971_520)

    @model_validator(mode="after")
    def validate_transport_fields(self) -> "McpServerConfig":
        """检查传输必填项、远程地址和 Tool 白名单冲突。"""

        if self.transport == "stdio" and not self.command:
            raise ValueError("stdio MCP server requires command")
        if self.transport == "streamable_http" and not self.url:
            raise ValueError("streamable_http MCP server requires url")
        if self.transport == "streamable_http" and self.url:
            parsed = urlparse(self.url)
            # 远程 MCP 可能携带用户数据，明文 HTTP 不允许进入共享配置。
            if parsed.scheme != "https":
                raise ValueError("streamable_http MCP server requires an https URL")
            # 阻止通过配置把远程请求转向本机服务。以后若确实需要本地 HTTP MCP，
            # 应增加单独的开发模式配置，而不是放宽所有环境。
            if parsed.hostname in {"localhost", "127.0.0.1", "::1"}:
                raise ValueError("loopback MCP URL is not allowed in shared configuration")
        if set(self.allowed_tools) & set(self.denied_tools):
            raise ValueError("a tool cannot be both allowed and denied")
        return self

    def permits_tool(self, tool_name: str) -> bool:
        """判断外部 Tool 是否通过本地名称白名单。

        禁止列表先执行；允许列表为空时表示没有额外名称限制。当前示例配置始终
        显式填写 allowed_tools，避免 Server 升级后自动引入新能力。
        """

        if tool_name in self.denied_tools:
            return False
        return not self.allowed_tools or tool_name in self.allowed_tools

    def risk_for(self, tool_name: str) -> McpRiskLevel:
        """取得 Tool 风险等级，未配置项使用偏保守的默认等级。"""

        return self.tool_risk_levels.get(tool_name, self.default_risk_level)


class McpSettingsFile(BaseModel):
    """整个 YAML 文件的根模型。"""

    servers: list[McpServerConfig] = Field(default_factory=list)

    @model_validator(mode="after")
    def reject_duplicate_names(self) -> "McpSettingsFile":
        """拒绝重名 Server，避免 Tool 前缀冲突和状态记录互相覆盖。"""

        names = [server.name for server in self.servers]
        if len(names) != len(set(names)):
            raise ValueError("MCP server names must be unique")
        return self


class McpToolDescriptor(BaseModel):
    """通过 list_tools 发现并经过白名单过滤后的本地 Tool 描述。

    Adapter 只依赖该对象，不持有第三方 SDK Tool 实例。这样描述可以安全地用于
    状态接口、注册表和后续数据库 Schema 快照。
    """

    local_name: str
    server_name: str
    external_name: str
    description: str = ""
    input_schema: dict = Field(default_factory=dict)
    risk_level: McpRiskLevel = "sensitive_write"
    max_response_bytes: int = 2_097_152


class McpServerStatus(BaseModel):
    """供管理接口读取的脱敏运行状态，不包含命令参数和环境变量值。"""

    name: str
    enabled: bool
    connected: bool = False
    transport: McpTransport
    tool_count: int = 0
    error: str | None = None
