from uuid import uuid4

from app.db.connection import get_connection


def _json(value: dict | list | None):
    # psycopg 需要用 Json 包装 dict/list，才能写入 PostgreSQL jsonb 字段。
    from psycopg.types.json import Json

    return Json(value) if value is not None else None


class QueryRepository:
    """Query / Answer 数据访问层。

    对应数据库表：
    - queries：用户问题；
    - answers：AI 最终回答。

    Service 层只调用这里的方法，不直接操作 SQL。
    """

    def create_query(self, data: dict) -> str:
        # 创建用户问题记录。query_id 由服务端生成，方便后续链路关联。
        query_id = data.get("id") or str(uuid4())
        with get_connection() as conn:
            conn.execute(
                """
                INSERT INTO queries (
                    id, request_id, user_id, session_id, query_text,
                    query_type, stream, context_json, status
                )
                VALUES (%s::uuid, %s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    query_id,
                    data["request_id"],
                    data["user_id"],
                    data.get("session_id"),
                    data["query_text"],
                    data.get("query_type"),
                    data.get("stream", False),
                    _json(data.get("context_json")),
                    data.get("status", "created"),
                ),
            )
        return query_id

    def create_answer(self, data: dict) -> str:
        # 保存最终回答。当前写入非流式 answers；流式分片后续写 answer_chunks。
        answer_id = data.get("id") or str(uuid4())
        with get_connection() as conn:
            conn.execute(
                """
                INSERT INTO answers (
                    id, query_id, request_id, mode, status,
                    answer_text, result_json, usage_json, error_message
                )
                VALUES (%s::uuid, %s::uuid, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    answer_id,
                    data["query_id"],
                    data["request_id"],
                    data.get("mode", "non_stream"),
                    data.get("status", "completed"),
                    data.get("answer_text"),
                    _json(data.get("result_json")),
                    _json(data.get("usage_json")),
                    data.get("error_message"),
                ),
            )
        return answer_id
