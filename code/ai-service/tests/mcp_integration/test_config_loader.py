"""MCP YAML 配置解析、白名单和配置约束测试。"""

from pathlib import Path

import pytest

from app.integrations.mcp.config_loader import load_mcp_settings
from app.integrations.mcp.exceptions import McpConfigurationError


def test_load_mcp_settings_and_permissions(tmp_path: Path):
    """合法配置应正确生成 Server 模型，并按白名单、黑名单判断 Tool 权限。"""

    # 使用 pytest 临时目录，不读取开发者本机的真实 MCP 配置或 Secret。
    config_path = tmp_path / "mcp.yaml"
    config_path.write_text(
        """
servers:
  - name: filesystem
    enabled: true
    transport: stdio
    command: npx.cmd
    allowed_tools: [read_text_file]
    denied_tools: [write_file]
    tool_risk_levels:
      read_text_file: read_only
""",
        encoding="utf-8",
    )

    settings = load_mcp_settings(str(config_path))
    server = settings.servers[0]

    assert server.permits_tool("read_text_file") is True
    assert server.permits_tool("write_file") is False
    assert server.risk_for("read_text_file") == "read_only"


def test_duplicate_server_names_are_rejected(tmp_path: Path):
    """拒绝重复 Server 名称，防止 Manager 字典索引发生静默覆盖。"""

    config_path = tmp_path / "mcp.yaml"
    config_path.write_text(
        """
servers:
  - name: duplicate
    transport: stdio
    command: one
  - name: duplicate
    transport: stdio
    command: two
""",
        encoding="utf-8",
    )

    with pytest.raises(McpConfigurationError):
        load_mcp_settings(str(config_path))
