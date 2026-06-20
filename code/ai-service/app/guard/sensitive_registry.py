SENSITIVE_TOOLS = {
    # 修改用户资料属于敏感操作，需要用户授权。
    "update_user_profile",
    # 删除用户数据不可自动执行，需要授权。
    "delete_user_data",
    # 权限变更会影响系统访问控制，需要授权。
    "update_permission",
    # 批量导入可能覆盖大量数据，需要授权。
    "bulk_import",
    # 外发数据可能涉及隐私或合规风险，需要授权。
    "external_data_send",
    # 可能产生费用的模型调用需要用户确认。
    "paid_model_call",
}


def is_sensitive_tool(tool_name: str) -> bool:
    # 当前按 Tool 名称判断；后续可以扩展为按参数、用户角色、数据范围综合判断。
    return tool_name in SENSITIVE_TOOLS
