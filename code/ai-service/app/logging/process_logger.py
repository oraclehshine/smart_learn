from app.db.repositories.log_repo import LogRepository


class ProcessLogger:
    """业务过程日志门面。

    Service/Agent/Skill 不直接调用 LogRepository，
    而是通过 Logger 表达“我要记录过程数据”。
    后续可在这里统一做脱敏、采样、失败降级。
    """

    def log(self, data: dict) -> None:
        LogRepository().write_business_process(data)
