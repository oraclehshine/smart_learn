from app.integrations.mcp.models import McpRiskLevel

# 风险等级由 ai-service 管理员在本地 YAML 中配置，不能由第三方 Server 自行声明。
# write_limited 虽然写入范围有限，但仍会改变外部状态，因此也必须进入用户授权流程。
SENSITIVE_MCP_RISK_LEVELS: set[McpRiskLevel] = {
    "write_limited",
    "sensitive_write",
    "process_control",
}


def is_sensitive_mcp_risk(risk_level: McpRiskLevel) -> bool:
    """判断外部 Tool 是否需要经过敏感操作记录层和用户授权。"""

    return risk_level in SENSITIVE_MCP_RISK_LEVELS
