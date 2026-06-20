from abc import ABC, abstractmethod

from app.schemas.tool import ToolResult


class BaseTool(ABC):
    """Tool 抽象基类。

    Tool 是最底层的可执行动作，例如查询 OSS 索引、调用模型、写文件、修改用户信息。
    Tool 必须返回统一的 ToolResult，方便 Agent 判断成功、失败、是否等待授权。

    注意：
    - Tool 自身只描述是否敏感；
    - 是否放行由 ToolGuard 统一判断；
    - 不建议在 Tool 内部直接处理用户授权流程。
    """

    name: str
    is_sensitive: bool = False

    @abstractmethod
    def run(self, arguments: dict) -> ToolResult:
        raise NotImplementedError
