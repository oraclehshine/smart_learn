from threading import RLock

from app.tools.base import BaseTool
from app.tools.content_asset_tools import GetContentAssetTool
from app.tools.generation_tools import GenerateDocumentTool
from app.tools.knowledge_tools import KnowledgeRetrievalTool
from app.tools.mermaid_tools import MermaidMindMapTool
from app.tools.user_tools import UpdateUserProfileTool
from app.tools.web_search_tools import TavilyWebSearchTool

# Registry 同时容纳项目原生 Tool 和运行时发现的 MCP Tool。
# 原生 Tool 在模块加载时注册；MCP Tool 使用 mcp.{server}.{tool} 名称动态加入。
_TOOLS: dict[str, BaseTool] = {
    GenerateDocumentTool.name: GenerateDocumentTool(),
    GetContentAssetTool.name: GetContentAssetTool(),
    UpdateUserProfileTool.name: UpdateUserProfileTool(),
    TavilyWebSearchTool.name: TavilyWebSearchTool(),
    KnowledgeRetrievalTool.name: KnowledgeRetrievalTool(),
    MermaidMindMapTool.name: MermaidMindMapTool(),
}
# FastAPI 请求线程、应用生命周期和测试代码可能并发访问 Registry。
# 使用可重入锁保护“检查后写入”和批量删除，避免名称覆盖或遍历期间修改字典。
_LOCK = RLock()


def get_tool(name: str) -> BaseTool:
    """按唯一名称返回 Tool；名称不存在时沿用字典的 ``KeyError`` 语义。"""

    # Tool 注册表是 Skill 获取底层能力的统一入口。调用方不需要判断能力来自
    # 本地实现还是 MCP Server，两者都遵循 BaseTool.run 契约。
    with _LOCK:
        return _TOOLS[name]


def register_tool(tool: BaseTool, replace: bool = False) -> None:
    """注册本地或外部 Tool；默认拒绝覆盖已有名称。

    ``replace`` 只用于明确的热更新场景。默认禁止覆盖可以防止恶意或误配置的
    MCP Tool 使用同名方式替换项目原生能力。
    """

    with _LOCK:
        if tool.name in _TOOLS and not replace:
            raise ValueError(f"tool already registered: {tool.name}")
        _TOOLS[tool.name] = tool


def unregister_tools_by_prefix(prefix: str) -> None:
    """原子删除指定前缀的 Tool，主要用于刷新或关闭 MCP 动态能力。"""

    with _LOCK:
        # 先生成名称副本再删除，避免在迭代字典时改变其大小。
        names = [name for name in _TOOLS if name.startswith(prefix)]
        for name in names:
            del _TOOLS[name]


def list_tool_names() -> list[str]:
    """返回排序后的名称快照，使 API 输出和测试断言保持稳定。"""

    with _LOCK:
        return sorted(_TOOLS)
