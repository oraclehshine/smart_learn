"""Legacy tables from the psycopg era, now defined as SQLAlchemy models.

These tables are used by the existing repositories in app/db/repositories/.
They exist alongside the new models in models.py until the repos are fully
migrated to use the new ORM models directly.
"""

from sqlalchemy import Column, String, Integer, Text, Boolean
from app.storage.database import Base


class LegacyQuery(Base):
    __tablename__ = "queries"

    id = Column(String, primary_key=True)
    request_id = Column(String, nullable=False)
    user_id = Column(String, nullable=False)
    session_id = Column(String, nullable=True)
    query_text = Column(Text, nullable=False)
    query_type = Column(String, nullable=True)
    stream = Column(Boolean, default=False)
    context_json = Column(Text, nullable=True)
    status = Column(String, default="created")


class LegacyAnswer(Base):
    __tablename__ = "answers"

    id = Column(String, primary_key=True)
    query_id = Column(String, nullable=False)
    request_id = Column(String, nullable=False)
    mode = Column(String, default="non_stream")
    status = Column(String, default="completed")
    answer_text = Column(Text, nullable=True)
    result_json = Column(Text, nullable=True)
    usage_json = Column(Text, nullable=True)
    error_message = Column(Text, nullable=True)


class LegacyPromptExtraction(Base):
    __tablename__ = "prompt_extractions"

    id = Column(String, primary_key=True)
    request_id = Column(String, nullable=False)
    query_id = Column(String, nullable=False)
    raw_prompt = Column(Text, nullable=False)
    extracted_prompt = Column(Text, nullable=False)
    keywords_json = Column(Text, nullable=True)
    related_asset_ids = Column(Text, nullable=True)
    meta_json = Column(Text, nullable=True)


class LegacyIntentLog(Base):
    __tablename__ = "intent_logs"

    id = Column(String, primary_key=True)
    request_id = Column(String, nullable=False)
    query_id = Column(String, nullable=False)
    extraction_id = Column(String, nullable=True)
    model_name = Column(String, nullable=False)
    intent_type = Column(String, nullable=False)
    confidence = Column(String, nullable=False)
    route_advice_json = Column(Text, nullable=True)
    reason = Column(Text, nullable=True)
    input_json = Column(Text, nullable=True)
    output_json = Column(Text, nullable=True)
    meta_json = Column(Text, nullable=True)


class LegacyAgentRun(Base):
    __tablename__ = "agent_runs"

    id = Column(String, primary_key=True)
    request_id = Column(String, nullable=False)
    query_id = Column(String, nullable=True)
    user_id = Column(String, nullable=False)
    intent_type = Column(String, nullable=False)
    target_agent = Column(String, nullable=False)
    status = Column(String, default="running")
    input_json = Column(Text, nullable=True)
    output_json = Column(Text, nullable=True)
    error_message = Column(Text, nullable=True)
    finished_at = Column(String, nullable=True)
    updated_at = Column(String, nullable=True)


class LegacyBusinessProcessLog(Base):
    __tablename__ = "business_process_logs"

    id = Column(String, primary_key=True)
    request_id = Column(String, nullable=False)
    agent_run_id = Column(String, nullable=True)
    stage = Column(String, nullable=False)
    module_name = Column(String, default="unknown")
    input_json = Column(Text, nullable=True)
    output_json = Column(Text, nullable=True)
    status = Column(String, default="completed")
    meta_json = Column(Text, nullable=True)


class LegacyOperationLog(Base):
    __tablename__ = "operation_logs"

    id = Column(String, primary_key=True)
    request_id = Column(String, nullable=False)
    agent_run_id = Column(String, nullable=True)
    operator_type = Column(String, nullable=True)
    operator_id = Column(String, nullable=True)
    level = Column(String, default="info")
    event_type = Column(String, nullable=False)
    message = Column(Text, nullable=True)
    detail_json = Column(Text, nullable=True)
    meta_json = Column(Text, nullable=True)
