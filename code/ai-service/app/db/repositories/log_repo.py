from uuid import uuid4

from app.db.connection import get_connection


def _json(value: dict | list | None):
    # 日志 detail/input/output 多为结构化数据，统一写入 jsonb。
    from psycopg.types.json import Json

    return Json(value) if value is not None else None


class LogRepository:
    """日志数据访问层。

    business_process_logs 记录每一步输入输出；
    operation_logs 记录动作、状态变化和审计事件。
    """

    def write_business_process(self, data: dict) -> None:
        # 写业务过程日志，例如提示词抽取输入输出、意图识别结果。
        with get_connection() as conn:
            conn.execute(
                """
                INSERT INTO business_process_logs (
                    id, request_id, agent_run_id, stage, module_name,
                    input_json, output_json, status, metadata
                )
                VALUES (%s::uuid, %s, %s::uuid, %s, %s, %s, %s, %s, %s)
                """,
                (
                    data.get("id") or str(uuid4()),
                    data["request_id"],
                    data.get("agent_run_id"),
                    data["stage"],
                    data.get("module_name", "unknown"),
                    _json(data.get("input_json")),
                    _json(data.get("output_json")),
                    data.get("status", "completed"),
                    _json(data.get("metadata")),
                ),
            )

    def write_operation(self, data: dict) -> None:
        # 写操作日志，例如 Query 创建、Agent 启动、敏感授权取消等。
        with get_connection() as conn:
            conn.execute(
                """
                INSERT INTO operation_logs (
                    id, request_id, agent_run_id, operator_type, operator_id,
                    level, event_type, message, detail_json, metadata
                )
                VALUES (%s::uuid, %s, %s::uuid, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    data.get("id") or str(uuid4()),
                    data["request_id"],
                    data.get("agent_run_id"),
                    data.get("operator_type"),
                    data.get("operator_id"),
                    data.get("level", "info"),
                    data["event_type"],
                    data.get("message", data["event_type"]),
                    _json(data.get("detail_json")),
                    _json(data.get("metadata")),
                ),
            )
