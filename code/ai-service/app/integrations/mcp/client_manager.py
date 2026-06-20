from functools import lru_cache
from threading import RLock

from app.config import get_settings
from app.integrations.mcp.async_runtime import AsyncRuntime
from app.integrations.mcp.client import McpClient
from app.integrations.mcp.config_loader import load_mcp_settings
from app.integrations.mcp.exceptions import McpToolNotFoundError
from app.integrations.mcp.models import McpServerConfig, McpServerStatus, McpToolDescriptor


class McpClientManager:
    """管理 MCP Server 配置、发现结果、运行状态和同步调用桥接。

    Manager 是 MCP 集成的进程级入口。它不会把 Server 命令或 Secret 暴露给
    Agent，只提供经过过滤的 ToolDescriptor、脱敏状态和调用方法。

    当前 Manager 不维护长连接，每次操作由 McpClient 创建短会话；AsyncRuntime
    负责让同步 McpToolAdapter 能调用这些异步方法。
    """

    def __init__(self, config_path: str) -> None:
        """读取配置并建立初始状态，构造阶段不会连接或启动任何 Server。"""

        settings_file = load_mcp_settings(config_path)

        # 按 Server 名称建立索引，后续 ToolDescriptor 可以快速找到所属配置。
        self._configs: dict[str, McpServerConfig] = {
            server.name: server for server in settings_file.servers
        }
        # descriptors 只保存最近一次发现成功且通过白名单的 Tool。
        self._descriptors: dict[str, McpToolDescriptor] = {}

        # 即使 Server 被禁用，也保留状态记录，便于管理接口显示配置是否生效。
        self._statuses: dict[str, McpServerStatus] = {
            server.name: McpServerStatus(
                name=server.name,
                enabled=server.enabled,
                transport=server.transport,
            )
            for server in settings_file.servers
        }
        self._runtime = AsyncRuntime()

        # FastAPI 管理接口和后台 Runtime 可能同时读取发现结果，用 RLock 保护快照替换。
        self._lock = RLock()

    async def discover_tools(self) -> list[McpToolDescriptor]:
        """依次连接已启用 Server，发现 Tool 并刷新状态快照。

        单个 Server 失败只更新该 Server 的 error，不中断其他 Server 的发现流程。
        这保证一个第三方进程损坏时，FastAPI 和其他本地 Tool 仍然可用。
        """

        discovered: dict[str, McpToolDescriptor] = {}

        for config in self._configs.values():
            if not config.enabled:
                continue
            try:
                descriptors = await McpClient(config).list_tools()
                # local_name 已包含 Server 前缀，字典可同时用于去重和快照替换。
                discovered.update({item.local_name: item for item in descriptors})
                self._statuses[config.name] = McpServerStatus(
                    name=config.name,
                    enabled=True,
                    connected=True,
                    transport=config.transport,
                    tool_count=len(descriptors),
                )
            except Exception as exc:
                # 状态接口只返回异常文本，不返回命令参数或子进程环境变量。
                self._statuses[config.name] = McpServerStatus(
                    name=config.name,
                    enabled=True,
                    connected=False,
                    transport=config.transport,
                    error=str(exc),
                )

        with self._lock:
            # 整体替换快照，避免读线程观察到一半新、一半旧的数据。
            self._descriptors = discovered
        return list(discovered.values())

    def discover_tools_sync(self, timeout_seconds: int = 60) -> list[McpToolDescriptor]:
        """供脚本和同步启动流程使用的 Tool 发现入口。"""

        return self._runtime.run(self.discover_tools(), timeout_seconds)

    async def call_tool(self, descriptor: McpToolDescriptor, arguments: dict):
        """根据描述对象找到 Server，并发起异步 Tool 调用。"""

        config = self._configs.get(descriptor.server_name)
        if not config:
            raise McpToolNotFoundError(f"MCP server {descriptor.server_name} is not configured")
        return await McpClient(config).call_tool(descriptor.external_name, arguments)

    def call_tool_sync(self, descriptor: McpToolDescriptor, arguments: dict):
        """供同步 McpToolAdapter 使用的调用入口。

        额外增加 2 秒用于 Session 建立和清理，实际 MCP call 仍受 Server 配置中的
        timeout_seconds 约束。
        """

        config = self._configs.get(descriptor.server_name)
        timeout = config.timeout_seconds if config else 30
        return self._runtime.run(self.call_tool(descriptor, arguments), timeout + 2)

    def list_descriptors(self) -> list[McpToolDescriptor]:
        """返回 Tool 描述快照副本，调用方不能直接修改内部字典。"""

        with self._lock:
            return list(self._descriptors.values())

    def list_statuses(self) -> list[McpServerStatus]:
        """返回 Server 脱敏状态，供只读管理接口展示。"""

        return list(self._statuses.values())

    def close(self) -> None:
        """关闭同步兼容层的后台事件循环。"""

        self._runtime.close()


@lru_cache
def get_mcp_client_manager() -> McpClientManager:
    """获取进程级 Manager，避免每个 HTTP 请求创建新的后台线程。"""

    return McpClientManager(get_settings().mcp_config_path)


def reset_mcp_client_manager() -> None:
    """关闭并清除单例，供 FastAPI 退出和测试环境重新加载配置。"""

    if get_mcp_client_manager.cache_info().currsize:
        get_mcp_client_manager().close()
    get_mcp_client_manager.cache_clear()
