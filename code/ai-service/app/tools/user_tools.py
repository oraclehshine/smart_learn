from uuid import uuid4

from app.schemas.tool import ToolError, ToolResult
from app.tools.base import BaseTool


class UpdateUserProfileTool(BaseTool):
    """用户信息修改 Tool。

    这是典型敏感操作示例：修改用户资料会影响真实业务状态，
    因此 is_sensitive=True，必须经过 ToolGuard 创建授权请求后才能继续。

    当前 run 方法不会真正修改用户信息，只返回 pending_approval 占位结果。
    后续授权通过后，应由恢复执行流程再次调用真实更新逻辑。
    """

    name = "update_user_profile"
    is_sensitive = True

    def run(self, arguments: dict) -> ToolResult:
        # 理论上敏感 Tool 不应被直接执行；如果被直接调用，也返回需要授权。
        return ToolResult(
            tool_call_id=str(uuid4()),
            tool_name=self.name,
            success=False,
            status="pending_approval",
            error=ToolError(code="APPROVAL_REQUIRED", message="user approval is required"),
            metadata={"is_sensitive": self.is_sensitive},
        )
