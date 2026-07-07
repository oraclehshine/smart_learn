from uuid import uuid4

from app.db.connection import get_connection


class QueryRepository:
    def create_query(self, data: dict) -> str:
        query_id = data.get("id") or str(uuid4())
        with get_connection() as db:
            from sqlalchemy import text

            db.execute(
                text(
                    """
                    INSERT INTO queries (
                        id, request_id, user_id, session_id, query_text,
                        query_type, stream, context_json, status
                    )
                    VALUES (:id, :request_id, :user_id, :session_id, :query_text,
                            :query_type, :stream, :context_json, :status)
                    """
                ),
                {
                    "id": query_id,
                    "request_id": data["request_id"],
                    "user_id": data["user_id"],
                    "session_id": data.get("session_id"),
                    "query_text": data["query_text"],
                    "query_type": data.get("query_type"),
                    "stream": data.get("stream", False),
                    "context_json": None,
                    "status": data.get("status", "created"),
                },
            )
        return query_id

    def create_answer(self, data: dict) -> str:
        answer_id = data.get("id") or str(uuid4())
        with get_connection() as db:
            from sqlalchemy import text

            db.execute(
                text(
                    """
                    INSERT INTO answers (
                        id, query_id, request_id, mode, status,
                        answer_text, result_json, usage_json, error_message
                    )
                    VALUES (:id, :query_id, :request_id, :mode, :status,
                            :answer_text, :result_json, :usage_json, :error_message)
                    """
                ),
                {
                    "id": answer_id,
                    "query_id": data["query_id"],
                    "request_id": data["request_id"],
                    "mode": data.get("mode", "non_stream"),
                    "status": data.get("status", "completed"),
                    "answer_text": data.get("answer_text"),
                    "result_json": None,
                    "usage_json": None,
                    "error_message": data.get("error_message"),
                },
            )
        return answer_id
