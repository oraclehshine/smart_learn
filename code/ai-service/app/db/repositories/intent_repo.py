from uuid import uuid4

from app.db.connection import get_connection


class IntentRepository:
    def create_prompt_extraction(self, data: dict) -> str:
        extraction_id = data.get("id") or str(uuid4())
        with get_connection() as db:
            from sqlalchemy import text

            db.execute(
                text(
                    """
                    INSERT INTO prompt_extractions (
                        id, request_id, query_id, raw_prompt, extracted_prompt,
                        keywords_json, related_asset_ids, meta_json
                    )
                    VALUES (:id, :request_id, :query_id, :raw_prompt, :extracted_prompt,
                            :keywords_json, :related_asset_ids, :meta_json)
                    """
                ),
                {
                    "id": extraction_id,
                    "request_id": data["request_id"],
                    "query_id": data["query_id"],
                    "raw_prompt": data["raw_prompt"],
                    "extracted_prompt": data["extracted_prompt"],
                    "keywords_json": None,
                    "related_asset_ids": None,
                    "meta_json": None,
                },
            )
        return extraction_id

    def create_intent_log(self, data: dict) -> str:
        intent_id = data.get("id") or str(uuid4())
        with get_connection() as db:
            from sqlalchemy import text

            db.execute(
                text(
                    """
                    INSERT INTO intent_logs (
                        id, request_id, query_id, extraction_id, model_name,
                        intent_type, confidence, route_advice_json, reason,
                        input_json, output_json, meta_json
                    )
                    VALUES (:id, :request_id, :query_id, :extraction_id, :model_name,
                            :intent_type, :confidence, :route_advice_json, :reason,
                            :input_json, :output_json, :meta_json)
                    """
                ),
                {
                    "id": intent_id,
                    "request_id": data["request_id"],
                    "query_id": data["query_id"],
                    "extraction_id": data.get("extraction_id"),
                    "model_name": data["model_name"],
                    "intent_type": data["intent_type"],
                    "confidence": data["confidence"],
                    "route_advice_json": None,
                    "reason": data.get("reason"),
                    "input_json": None,
                    "output_json": None,
                    "meta_json": None,
                },
            )
        return intent_id
