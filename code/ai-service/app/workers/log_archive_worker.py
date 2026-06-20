from app.services.archive_service import ArchiveService


def run_log_archive_once() -> None:
    # 单次日志归档入口，后续可由定时任务或 Worker 调度。
    ArchiveService().archive_expired_logs()
