from uuid import uuid4

from app.db.connection import get_connection


def _json(value: dict | list | None):
    # 将复杂上下文写入 jsonb 字段。
    from psycopg.types.json import Json

    return Json(value) if value is not None else None


class AgentRepository:
    """Agent 执行记录数据访问层。

    agent_runs 是一次 Agent 工作流的主状态表。
    它记录开始、完成、失败、等待授权等状态，便于追踪任务生命周期。
    """

    def create_agent_run(self, data: dict) -> str:
        # Agent 开始执行时创建 running 状态记录。
        agent_run_id = data.get("id") or str(uuid4())
        with get_connection() as conn:
            conn.execute(
                """
                INSERT INTO agent_runs (
                    id, request_id, query_id, user_id, intent_type,
                    target_agent, status, input_json
                )
                VALUES (%s::uuid, %s, %s::uuid, %s, %s, %s, %s, %s)
                """,
                (
                    agent_run_id,
                    data["request_id"],
                    data.get("query_id"),
                    data["user_id"],
                    data["intent_type"],
                    data["target_agent"],
                    data.get("status", "running"),
                    _json(data.get("input_json")),
                ),
            )
        return agent_run_id

    def complete_agent_run(self, agent_run_id: str, output_json: dict) -> None:
        # Agent 正常完成时写入输出并标记 completed。
        with get_connection() as conn:
            conn.execute(
                """
                UPDATE agent_runs
                SET status = 'completed',
                    output_json = %s,
                    finished_at = now(),
                    updated_at = now()
                WHERE id = %s::uuid
                """,
                (_json(output_json), agent_run_id),
            )

    def fail_agent_run(self, agent_run_id: str, error_message: str) -> None:
        # Agent 失败时写入错误摘要，供 operation_logs 和排查使用。
        with get_connection() as conn:
            conn.execute(
                """
                UPDATE agent_runs
                SET status = 'failed',
                    error_message = %s,
                    finished_at = now(),
                    updated_at = now()
                WHERE id = %s::uuid
                """,
                (error_message, agent_run_id),
            )
