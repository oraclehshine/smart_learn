from uuid import uuid4

from app.db.connection import get_connection


def _json(value: dict | list | None):
    # 将 Python dict/list 转换为 PostgreSQL jsonb 参数。
    from psycopg.types.json import Json

    return Json(value) if value is not None else None


class IntentRepository:
    """意图识别相关数据访问层。

    包含两个阶段：
    1. prompt_extractions：小模型识别前的提示词抽取；
    2. intent_logs：小模型识别后的意图、置信度和路由建议。
    """

    def create_prompt_extraction(self, data: dict) -> str:
        # 保存意图识别前的核心提示词，方便后续分析小模型输入质量。
        extraction_id = data.get("id") or str(uuid4())
        with get_connection() as conn:
            conn.execute(
                """
                INSERT INTO prompt_extractions (
                    id, request_id, query_id, raw_prompt, extracted_prompt,
                    keywords_json, related_asset_ids, metadata
                )
                VALUES (%s::uuid, %s, %s::uuid, %s, %s, %s, %s, %s)
                """,
                (
                    extraction_id,
                    data["request_id"],
                    data["query_id"],
                    data["raw_prompt"],
                    data["extracted_prompt"],
                    _json(data.get("keywords")),
                    _json(data.get("related_asset_ids")),
                    _json(data.get("metadata")),
                ),
            )
        return extraction_id

    def create_intent_log(self, data: dict) -> str:
        # 保存小模型输出，包括 intent_type、confidence 和 route_advice。
        intent_id = data.get("id") or str(uuid4())
        with get_connection() as conn:
            conn.execute(
                """
                INSERT INTO intent_logs (
                    id, request_id, query_id, extraction_id, model_name,
                    intent_type, confidence, route_advice_json, reason,
                    input_json, output_json, metadata
                )
                VALUES (%s::uuid, %s, %s::uuid, %s::uuid, %s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    intent_id,
                    data["request_id"],
                    data["query_id"],
                    data.get("extraction_id"),
                    data["model_name"],
                    data["intent_type"],
                    data["confidence"],
                    _json(data["route_advice_json"]),
                    data.get("reason"),
                    _json(data.get("input_json")),
                    _json(data.get("output_json")),
                    _json(data.get("metadata")),
                ),
            )
        return intent_id
