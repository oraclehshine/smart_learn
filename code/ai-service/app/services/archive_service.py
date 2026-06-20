class ArchiveService:
    """日志归档服务占位。

    根据数据库规范，热数据在 PostgreSQL 保留三天，
    超过三天的日志可归档为 jsonl.gz 并上传到 OSS。
    """

    def archive_expired_logs(self) -> None:
        return None
