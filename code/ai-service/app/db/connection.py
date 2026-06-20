from collections.abc import Iterator
from contextlib import contextmanager

from app.config import get_settings


@contextmanager
def get_connection() -> Iterator[object]:
    """获取 PostgreSQL 连接。

    Repository 层统一通过这个上下文管理器访问数据库。
    正常执行会自动 commit；出现异常会 rollback，避免半写入状态。

    第一阶段使用简单连接；后续高并发场景可替换为连接池。
    """

    try:
        import psycopg
    except ImportError as exc:
        raise RuntimeError("psycopg is required for database access") from exc

    conn = psycopg.connect(get_settings().database_url)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
