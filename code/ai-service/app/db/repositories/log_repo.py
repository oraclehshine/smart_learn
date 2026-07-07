from uuid import uuid4

from app.db.connection import get_connection


class LogRepository:
    def write_business_process(self, data: dict) -> None:
        with get_connection() as db:
            from sqlalchemy import text

            db.execute(
                text(
                    """
                    INSERT INTO business_process_logs (
                        id, request_id, agent_run_id, stage, module_name,
                        input_json, output_json, status, meta_json
                    )
                    VALUES (:id, :request_id, :agent_run_id, :stage, :module_name,
                            :input_json, :output_json, :status, :meta_json)
                    """
                ),
                {
                    "id": data.get("id") or str(uuid4()),
                    "request_id": data["request_id"],
                    "agent_run_id": data.get("agent_run_id"),
                    "stage": data["stage"],
                    "module_name": data.get("module_name", "unknown"),
                    "input_json": None,
                    "output_json": None,
                    "status": data.get("status", "completed"),
                    "meta_json": None,
                },
            )

    def write_operation(self, data: dict) -> None:
        with get_connection() as db:
            from sqlalchemy import text

            db.execute(
                text(
                    """
                    INSERT INTO operation_logs (
                        id, request_id, agent_run_id, operator_type, operator_id,
                        level, event_type, message, detail_json, meta_json
                    )
                    VALUES (:id, :request_id, :agent_run_id, :operator_type, :operator_id,
                            :level, :event_type, :message, :detail_json, :meta_json)
                    """
                ),
                {
                    "id": data.get("id") or str(uuid4()),
                    "request_id": data["request_id"],
                    "agent_run_id": data.get("agent_run_id"),
                    "operator_type": data.get("operator_type"),
                    "operator_id": data.get("operator_id"),
                    "level": data.get("level", "info"),
                    "event_type": data["event_type"],
                    "message": data.get("message", data["event_type"]),
                    "detail_json": None,
                    "meta_json": None,
                },
            )
