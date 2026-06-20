from app.db.repositories.log_repo import LogRepository


class OperationLogger:
    """操作日志门面。

    用于记录动作和状态变化，比如 query_created、agent_started、query_completed。
    后续可在这里统一补充 operator、request_id 校验和敏感字段脱敏。
    """

    def log(self, data: dict) -> None:
        LogRepository().write_operation(data)
