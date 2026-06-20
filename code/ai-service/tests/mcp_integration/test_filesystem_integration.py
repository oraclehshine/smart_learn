"""真实 Filesystem MCP Server 的进程级集成测试。

该用例会通过 npx 启动第三方 stdio Server，因此默认跳过。显式设置
``AI_SERVICE_RUN_MCP_INTEGRATION_TESTS=true`` 后才执行，用于验证配置加载、
Tool 发现、适配器、ToolGuard 和文件读取的完整链路。
"""

import pytest

from app.config import get_settings
from app.guard.approval_service import ToolGuard
from app.integrations.mcp.client_manager import McpClientManager
from app.tools.mcp_tool_adapter import McpToolAdapter


@pytest.mark.skipif(
    not get_settings().run_mcp_integration_tests,
    reason="set AI_SERVICE_RUN_MCP_INTEGRATION_TESTS=true to run external MCP process",
)
def test_filesystem_mcp_can_read_allowed_document():
    """白名单 read_text_file 应能读取允许目录中的项目文档。"""

    manager = McpClientManager("config/mcp_servers.local.yaml")
    try:
        # 真实发现可能首次下载或启动 npm 包，因此使用比普通 Tool 更长的启动超时。
        descriptors = manager.discover_tools_sync(timeout_seconds=90)
        descriptor = next(item for item in descriptors if item.external_name == "read_text_file")
        tool = McpToolAdapter(descriptor, manager)

        # 从 ToolGuard 入口调用，确保集成测试覆盖实际执行路径，而非绕过安全层。
        result = ToolGuard().run_tool(
            tool,
            {
                "path": (
                    "F:/smart_learn/smart_learn/code/ai-service/"
                    "doc/单Agent调用不同Skill完成任务验证.md"
                )
            },
        )

        assert result.success is True
        assert result.metadata["source"] == "mcp"
    finally:
        # 无论断言是否通过都关闭后台事件循环，防止 pytest 退出时残留线程。
        manager.close()
