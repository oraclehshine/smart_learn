from pathlib import Path

import yaml

from app.integrations.mcp.exceptions import McpConfigurationError
from app.integrations.mcp.models import McpSettingsFile

# 当前文件位于 app/integrations/mcp，下标 3 对应 ai-service 项目根目录。
# 使用代码文件位置定位项目根目录，不依赖启动命令的当前工作目录。
PROJECT_ROOT = Path(__file__).resolve().parents[3]


def resolve_config_path(path_value: str) -> Path:
    """把配置中的相对路径转换为基于 ai-service 根目录的绝对路径。

    例如 ``config/mcp_servers.local.yaml`` 无论从哪个目录启动 uvicorn，都会解析为
    ``ai-service/config/mcp_servers.local.yaml``。``resolve`` 同时会规范化 ``..`` 和
    路径分隔符，便于日志和错误信息输出同一种路径形式。
    """

    path = Path(path_value)
    if not path.is_absolute():
        path = PROJECT_ROOT / path
    return path.resolve()


def load_mcp_settings(path_value: str) -> McpSettingsFile:
    """读取并校验 MCP YAML 配置。

    配置文件不存在时返回空配置，而不是阻止 FastAPI 启动。这样开发环境可以在
    没有 MCP 配置的情况下继续使用本地 Tool。文件存在但格式错误时必须抛出
    ``McpConfigurationError``，因为悄悄忽略错误配置可能造成白名单失效。
    """

    path = resolve_config_path(path_value)
    if not path.exists():
        return McpSettingsFile()

    try:
        # safe_load 禁止 YAML 构造任意 Python 对象，避免配置文件触发代码执行。
        raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        # Pydantic 在这里继续检查传输参数、风险等级、重复名称和响应上限。
        return McpSettingsFile.model_validate(raw)
    except (OSError, ValueError, yaml.YAMLError) as exc:
        raise McpConfigurationError(f"invalid MCP config {path}: {exc}") from exc
