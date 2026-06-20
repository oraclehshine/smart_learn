import os
import sys
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import timedelta

from dotenv import dotenv_values
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.client.streamable_http import streamable_http_client
from mcp.types import CallToolResult

from app.integrations.mcp.exceptions import McpServerUnavailableError, McpToolNotAllowedError
from app.integrations.mcp.config_loader import PROJECT_ROOT
from app.integrations.mcp.models import McpServerConfig, McpToolDescriptor

# stdio 子进程需要少量 Windows 运行环境才能找到 npx.cmd、临时目录和用户级程序。
# 这里不直接复制 os.environ，避免把 LLM Key、Tavily Key 等无关 Secret 交给第三方。
WINDOWS_RUNTIME_ENV_NAMES = {
    "PATH",
    "SystemRoot",
    "ComSpec",
    "TEMP",
    "TMP",
    "USERPROFILE",
    "APPDATA",
    "LOCALAPPDATA",
}


class McpClient:
    """连接并调用单个白名单 MCP Server。

    一个实例只对应一个 McpServerConfig。当前采用短会话模式：每次 list_tools 或
    call_tool 都建立会话、完成 initialize、执行请求并关闭连接。短会话效率不如
    连接池，但失败隔离简单，适合第一阶段验证。

    权限边界仍由本地配置和 ToolGuard 决定。MCP Server 自己返回的 Tool 描述不会
    自动获得执行权限。
    """

    def __init__(self, config: McpServerConfig) -> None:
        """保存经过 Pydantic 校验的 Server 配置。"""

        self.config = config

    def _build_process_env(self) -> dict[str, str]:
        """构造 stdio 子进程能看到的最小环境变量集合。

        项目 .env 先作为基础值，系统环境变量随后覆盖同名字段，符合部署平台通常
        使用系统变量覆盖本地文件的约定。最后只保留 Windows 运行变量和配置中
        env_names 明确声明的字段。
        """

        dotenv_env = {
            name: value
            for name, value in dotenv_values(PROJECT_ROOT / ".env").items()
            if value is not None
        }
        source_env = {**dotenv_env, **os.environ}
        allowed_names = WINDOWS_RUNTIME_ENV_NAMES | set(self.config.env_names)
        return {name: value for name, value in source_env.items() if name in allowed_names}

    @asynccontextmanager
    async def session(self) -> AsyncIterator[ClientSession]:
        """创建已经完成 MCP initialize 的 ClientSession。

        stdio 会启动固定命令的子进程；Streamable HTTP 会连接配置中的 HTTPS URL。
        调用方离开 async with 后，Session 和底层传输都会关闭。

        SDK、子进程、网络和初始化异常统一包装为 McpServerUnavailableError，避免
        上层依赖第三方异常类型。项目自己定义的权限异常会原样继续抛出。
        """

        timeout = timedelta(seconds=self.config.timeout_seconds)

        try:
            if self.config.transport == "stdio":
                # command 与 args 分开交给 SDK，不能把用户输入拼成 shell 命令。
                params = StdioServerParameters(
                    command=self.config.command or "",
                    args=self.config.args,
                    env=self._build_process_env(),
                    cwd=self.config.cwd,
                )
                async with stdio_client(params, errlog=sys.stderr) as (read_stream, write_stream):
                    # read_timeout_seconds 限制协议层等待时间，防止失联 Server 长期占用请求。
                    async with ClientSession(
                        read_stream,
                        write_stream,
                        read_timeout_seconds=timeout,
                    ) as session:
                        # 所有 list_tools/call_tool 之前都必须完成 MCP 初始化握手。
                        await session.initialize()
                        yield session
                return

            # 模型验证阶段已经要求 HTTPS，并拒绝 localhost 和回环地址。
            async with streamable_http_client(self.config.url or "") as (
                read_stream,
                write_stream,
                _,
            ):
                async with ClientSession(
                    read_stream,
                    write_stream,
                    read_timeout_seconds=timeout,
                ) as session:
                    await session.initialize()
                    yield session
        except Exception as exc:
            # 避免重复包装项目自己的异常，否则稳定错误码会丢失。
            if isinstance(exc, (McpToolNotAllowedError, McpServerUnavailableError)):
                raise
            raise McpServerUnavailableError(f"MCP server {self.config.name} failed: {exc}") from exc

    async def list_tools(self) -> list[McpToolDescriptor]:
        """发现 Server Tool，并只返回通过本地白名单的描述对象。

        本地名称增加 ``mcp.{server_name}.`` 前缀，既能避免不同 Server 的 Tool
        重名，也能让 Registry 在关闭 MCP 时按前缀批量移除。
        """

        descriptors: list[McpToolDescriptor] = []
        async with self.session() as session:
            result = await session.list_tools()

        for tool in result.tools:
            # list_tools 返回不等于允许执行；必须再次通过本地配置判断。
            if not self.config.permits_tool(tool.name):
                continue
            # 使用 alias 模式兼容 SDK JSON 字段 inputSchema 与 Python 字段 input_schema。
            raw = tool.model_dump(mode="json", by_alias=True)
            descriptors.append(
                McpToolDescriptor(
                    local_name=f"mcp.{self.config.name}.{tool.name}",
                    server_name=self.config.name,
                    external_name=tool.name,
                    description=tool.description or "",
                    input_schema=raw.get("inputSchema") or raw.get("input_schema") or {},
                    risk_level=self.config.risk_for(tool.name),
                    max_response_bytes=self.config.max_response_bytes,
                )
            )
        return descriptors

    async def call_tool(self, tool_name: str, arguments: dict) -> CallToolResult:
        """调用一个已允许的外部 Tool，并返回 SDK 原始结果。

        参数 Schema 校验和 ToolResult 转换由 McpToolAdapter 完成；Client 只处理协议
        调用。这里仍重复检查白名单，防止其他模块绕过 Adapter 直接调用 Client。
        """

        if not self.config.permits_tool(tool_name):
            raise McpToolNotAllowedError(
                f"tool {tool_name} is not allowed on MCP server {self.config.name}"
            )

        async with self.session() as session:
            # 单次调用使用 Server 自己的 timeout_seconds，不接受用户传入超时值。
            return await session.call_tool(
                tool_name,
                arguments=arguments,
                read_timeout_seconds=timedelta(seconds=self.config.timeout_seconds),
            )
