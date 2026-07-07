from uuid import uuid4

from app.db.connection import get_connection


class AgentRepository:
    def create_agent_run(self, data: dict) -> str:
        agent_run_id = data.get("id") or str(uuid4())
        with get_connection() as db:
            from sqlalchemy import text

            db.execute(
                text(
                    """
                    INSERT INTO agent_runs (
                        id, request_id, query_id, user_id, intent_type,
                        target_agent, status, input_json
                    )
                    VALUES (:id, :request_id, :query_id, :user_id, :intent_type,
                            :target_agent, :status, :input_json)
                    """
                ),
                {
                    "id": agent_run_id,
                    "request_id": data["request_id"],
                    "query_id": data.get("query_id"),
                    "user_id": data["user_id"],
                    "intent_type": data["intent_type"],
                    "target_agent": data["target_agent"],
                    "status": data.get("status", "running"),
                    "input_json": None,
                },
            )
        return agent_run_id

    def complete_agent_run(self, agent_run_id: str, output_json: dict) -> None:
        with get_connection() as db:
            from sqlalchemy import text

            db.execute(
                text(
                    """
                    UPDATE agent_runs
                    SET status = 'completed',
                        output_json = :output_json,
                        finished_at = datetime('now'),
                        updated_at = datetime('now')
                    WHERE id = :id
                    """
                ),
                {"id": agent_run_id, "output_json": None},
            )

    def fail_agent_run(self, agent_run_id: str, error_message: str) -> None:
        with get_connection() as db:
            from sqlalchemy import text

            db.execute(
                text(
                    """
                    UPDATE agent_runs
                    SET status = 'failed',
                        error_message = :error_message,
                        finished_at = datetime('now'),
                        updated_at = datetime('now')
                    WHERE id = :id
                    """
                ),
                {"id": agent_run_id, "error_message": error_message},
            )
