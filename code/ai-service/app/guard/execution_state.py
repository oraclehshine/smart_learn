from dataclasses import dataclass, field


@dataclass
class SuspendedExecution:
    """挂起执行上下文。

    当 ToolGuard 发现敏感 Tool 时，Agent 不应继续执行该 Tool，
    而是保存必要上下文，等待用户授权结果。

    当前类只是内存结构定义，后续应和 sensitive_approvals / agent_runs 结合，
    支持服务重启后恢复或终止挂起任务。
    """

    approval_id: str
    tool_name: str
    arguments: dict
    context: dict = field(default_factory=dict)
    status: str = "pending_approval"
