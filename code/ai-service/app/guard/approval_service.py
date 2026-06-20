from uuid import uuid4

from app.guard.sensitive_registry import is_sensitive_tool
from app.schemas.tool import ToolError, ToolResult
from app.tools.base import BaseTool


class ApprovalService:
    """敏感操作授权服务。

    负责创建授权记录、处理用户授权结果，并在后续恢复挂起执行。
    当前是骨架实现，尚未写入 sensitive_approvals 表。
    """

    def create_approval(self, tool_name: str, arguments: dict) -> str:
        # 后续这里应：
        # 1. 写入 sensitive_approvals；
        # 2. 保存 execution_state；
        # 3. 通过 API/后端通知用户确认。
        return str(uuid4())

    def approve(self, approval_id: str) -> None:
        # 后续这里应将授权状态更新为 approved，并恢复挂起 Tool。
        return None

    def reject(self, approval_id: str, reason: str) -> None:
        # 后续这里应将授权状态更新为 rejected/cancelled，并终止挂起执行。
        return None


class ToolGuard:
    """Tool 调用保护层。

    所有 Skill 调用 Tool 前都应该经过这里。
    这样敏感操作的判断、授权、挂起、恢复逻辑可以集中管理，
    避免散落在各个 Skill 或 Tool 中。
    """

    def run_tool(self, tool: BaseTool, arguments: dict) -> ToolResult:
        # 如果 Tool 标记为敏感，或命中敏感注册表，则不直接执行。
        if tool.is_sensitive or is_sensitive_tool(tool.name):
            approval_id = ApprovalService().create_approval(tool.name, arguments)
            return ToolResult(
                tool_call_id=str(uuid4()),
                tool_name=tool.name,
                success=False,
                status="pending_approval",
                error=ToolError(code="APPROVAL_REQUIRED", message="sensitive tool requires approval"),
                metadata={"is_sensitive": True, "approval_id": approval_id},
            )
        # 非敏感 Tool 直接放行执行。
        return tool.run(arguments)
