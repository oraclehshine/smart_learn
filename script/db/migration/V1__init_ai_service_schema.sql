DO $$
BEGIN
    CREATE EXTENSION IF NOT EXISTS vector;
EXCEPTION
    WHEN OTHERS THEN
        RAISE NOTICE 'pgvector extension is not available; skipped enabling vector extension. Error: %', SQLERRM;
END
$$;

CREATE TABLE IF NOT EXISTS content_assets (
    id uuid PRIMARY KEY,
    asset_type varchar(32) NOT NULL,
    biz_type varchar(64),
    biz_id varchar(64),
    title varchar(255) NOT NULL,
    bucket_name varchar(128) NOT NULL,
    object_key varchar(512) NOT NULL,
    content_type varchar(128),
    file_ext varchar(16),
    file_size bigint,
    checksum varchar(128),
    duration_seconds integer,
    text_excerpt text,
    process_status varchar(32) NOT NULL DEFAULT 'created',
    created_by varchar(64),
    metadata jsonb,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    deleted_at timestamptz,
    CONSTRAINT uq_content_assets_object UNIQUE (bucket_name, object_key)
);

CREATE TABLE IF NOT EXISTS queries (
    id uuid PRIMARY KEY,
    request_id varchar(64) NOT NULL,
    user_id varchar(64) NOT NULL,
    session_id varchar(64),
    query_text text NOT NULL,
    query_type varchar(64),
    stream boolean NOT NULL DEFAULT false,
    context_json jsonb,
    status varchar(32) NOT NULL DEFAULT 'created',
    metadata jsonb,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz,
    deleted_at timestamptz
);

CREATE TABLE IF NOT EXISTS answers (
    id uuid PRIMARY KEY,
    query_id uuid NOT NULL,
    request_id varchar(64) NOT NULL,
    mode varchar(32) NOT NULL,
    status varchar(32) NOT NULL DEFAULT 'created',
    answer_text text,
    result_json jsonb,
    usage_json jsonb,
    error_message text,
    metadata jsonb,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz,
    finished_at timestamptz,
    deleted_at timestamptz,
    CONSTRAINT fk_answers_query FOREIGN KEY (query_id) REFERENCES queries(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS answer_chunks (
    id uuid PRIMARY KEY,
    answer_id uuid NOT NULL,
    query_id uuid NOT NULL,
    request_id varchar(64) NOT NULL,
    mode varchar(32) NOT NULL DEFAULT 'stream',
    chunk_index integer NOT NULL,
    delta text,
    is_final boolean NOT NULL DEFAULT false,
    metadata jsonb,
    created_at timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT fk_answer_chunks_answer FOREIGN KEY (answer_id) REFERENCES answers(id) ON DELETE CASCADE,
    CONSTRAINT fk_answer_chunks_query FOREIGN KEY (query_id) REFERENCES queries(id) ON DELETE CASCADE,
    CONSTRAINT uq_answer_chunks_answer_index UNIQUE (answer_id, chunk_index)
);

CREATE TABLE IF NOT EXISTS prompt_extractions (
    id uuid PRIMARY KEY,
    request_id varchar(64) NOT NULL,
    query_id uuid NOT NULL,
    raw_prompt text NOT NULL,
    extracted_prompt text NOT NULL,
    keywords_json jsonb,
    related_asset_ids jsonb,
    metadata jsonb,
    created_at timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT fk_prompt_extractions_query FOREIGN KEY (query_id) REFERENCES queries(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS intent_logs (
    id uuid PRIMARY KEY,
    request_id varchar(64) NOT NULL,
    query_id uuid NOT NULL,
    extraction_id uuid,
    model_name varchar(128) NOT NULL,
    intent_type varchar(64) NOT NULL,
    confidence numeric(5,4) NOT NULL,
    route_advice_json jsonb NOT NULL,
    reason text,
    input_json jsonb,
    output_json jsonb,
    metadata jsonb,
    created_at timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT fk_intent_logs_query FOREIGN KEY (query_id) REFERENCES queries(id) ON DELETE CASCADE,
    CONSTRAINT fk_intent_logs_extraction FOREIGN KEY (extraction_id) REFERENCES prompt_extractions(id) ON DELETE SET NULL,
    CONSTRAINT ck_intent_logs_confidence CHECK (confidence >= 0 AND confidence <= 1)
);

CREATE TABLE IF NOT EXISTS agent_runs (
    id uuid PRIMARY KEY,
    request_id varchar(64) NOT NULL,
    query_id uuid,
    user_id varchar(64) NOT NULL,
    intent_type varchar(64) NOT NULL,
    target_agent varchar(128) NOT NULL,
    status varchar(32) NOT NULL DEFAULT 'created',
    input_json jsonb,
    output_json jsonb,
    error_message text,
    metadata jsonb,
    started_at timestamptz NOT NULL DEFAULT now(),
    finished_at timestamptz,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    deleted_at timestamptz,
    CONSTRAINT fk_agent_runs_query FOREIGN KEY (query_id) REFERENCES queries(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS skill_calls (
    id uuid PRIMARY KEY,
    agent_run_id uuid NOT NULL,
    skill_name varchar(128) NOT NULL,
    status varchar(32) NOT NULL DEFAULT 'created',
    input_json jsonb,
    output_json jsonb,
    error_message text,
    metadata jsonb,
    started_at timestamptz NOT NULL DEFAULT now(),
    finished_at timestamptz,
    created_at timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT fk_skill_calls_agent_run FOREIGN KEY (agent_run_id) REFERENCES agent_runs(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS tool_calls (
    id uuid PRIMARY KEY,
    agent_run_id uuid NOT NULL,
    skill_call_id uuid,
    tool_name varchar(128) NOT NULL,
    is_sensitive boolean NOT NULL DEFAULT false,
    status varchar(32) NOT NULL DEFAULT 'created',
    input_json jsonb,
    output_json jsonb,
    error_message text,
    metadata jsonb,
    started_at timestamptz,
    finished_at timestamptz,
    created_at timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT fk_tool_calls_agent_run FOREIGN KEY (agent_run_id) REFERENCES agent_runs(id) ON DELETE CASCADE,
    CONSTRAINT fk_tool_calls_skill_call FOREIGN KEY (skill_call_id) REFERENCES skill_calls(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS sensitive_approvals (
    id uuid PRIMARY KEY,
    agent_run_id uuid NOT NULL,
    tool_call_id uuid NOT NULL,
    user_id varchar(64) NOT NULL,
    approval_status varchar(32) NOT NULL DEFAULT 'pending_approval',
    operation_type varchar(64) NOT NULL,
    operation_summary text NOT NULL,
    request_payload jsonb,
    context_snapshot jsonb,
    expires_at timestamptz NOT NULL,
    approved_at timestamptz,
    rejected_at timestamptz,
    metadata jsonb,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT fk_sensitive_approvals_agent_run FOREIGN KEY (agent_run_id) REFERENCES agent_runs(id) ON DELETE CASCADE,
    CONSTRAINT fk_sensitive_approvals_tool_call FOREIGN KEY (tool_call_id) REFERENCES tool_calls(id) ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS business_process_logs (
    id uuid PRIMARY KEY,
    request_id varchar(64) NOT NULL,
    agent_run_id uuid,
    stage varchar(64) NOT NULL,
    module_name varchar(128) NOT NULL,
    input_json jsonb,
    output_json jsonb,
    status varchar(32) NOT NULL,
    metadata jsonb,
    created_at timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT fk_business_process_logs_agent_run FOREIGN KEY (agent_run_id) REFERENCES agent_runs(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS operation_logs (
    id uuid PRIMARY KEY,
    request_id varchar(64) NOT NULL,
    agent_run_id uuid,
    operator_type varchar(32),
    operator_id varchar(128),
    level varchar(16) NOT NULL,
    event_type varchar(64) NOT NULL,
    message text NOT NULL,
    detail_json jsonb,
    metadata jsonb,
    created_at timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT fk_operation_logs_agent_run FOREIGN KEY (agent_run_id) REFERENCES agent_runs(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS module_io_test_logs (
    id uuid PRIMARY KEY,
    module_name varchar(128) NOT NULL,
    module_type varchar(64) NOT NULL,
    test_case_id varchar(128),
    input_json jsonb NOT NULL,
    expected_output_json jsonb,
    actual_output_json jsonb,
    passed boolean NOT NULL,
    error_message text,
    metadata jsonb,
    created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS log_archives (
    id uuid PRIMARY KEY,
    archive_type varchar(64) NOT NULL,
    bucket_name varchar(128) NOT NULL,
    object_key varchar(512) NOT NULL,
    start_time timestamptz NOT NULL,
    end_time timestamptz NOT NULL,
    record_count integer NOT NULL,
    checksum varchar(128),
    metadata jsonb,
    created_at timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT uq_log_archives_object UNIQUE (bucket_name, object_key)
);

CREATE INDEX IF NOT EXISTS idx_content_assets_biz ON content_assets (biz_type, biz_id);
CREATE INDEX IF NOT EXISTS idx_content_assets_type_status ON content_assets (asset_type, process_status);
CREATE INDEX IF NOT EXISTS idx_content_assets_created_at ON content_assets (created_at);

CREATE INDEX IF NOT EXISTS idx_queries_user_created ON queries (user_id, created_at);
CREATE INDEX IF NOT EXISTS idx_queries_request_id ON queries (request_id);
CREATE INDEX IF NOT EXISTS idx_queries_status ON queries (status);

CREATE INDEX IF NOT EXISTS idx_answers_query_id ON answers (query_id);
CREATE INDEX IF NOT EXISTS idx_answer_chunks_answer_index ON answer_chunks (answer_id, chunk_index);

CREATE INDEX IF NOT EXISTS idx_prompt_extractions_query_id ON prompt_extractions (query_id);
CREATE INDEX IF NOT EXISTS idx_intent_logs_query_id ON intent_logs (query_id);
CREATE INDEX IF NOT EXISTS idx_intent_logs_intent_type ON intent_logs (intent_type);

CREATE INDEX IF NOT EXISTS idx_agent_runs_request_id ON agent_runs (request_id);
CREATE INDEX IF NOT EXISTS idx_agent_runs_status_created ON agent_runs (status, created_at);

CREATE INDEX IF NOT EXISTS idx_skill_calls_agent_run_id ON skill_calls (agent_run_id);
CREATE INDEX IF NOT EXISTS idx_tool_calls_agent_run_id ON tool_calls (agent_run_id);
CREATE INDEX IF NOT EXISTS idx_tool_calls_skill_call_id ON tool_calls (skill_call_id);
CREATE INDEX IF NOT EXISTS idx_tool_calls_sensitive_status ON tool_calls (is_sensitive, status);

CREATE INDEX IF NOT EXISTS idx_sensitive_approvals_status_expire ON sensitive_approvals (approval_status, expires_at);
CREATE INDEX IF NOT EXISTS idx_sensitive_approvals_tool_call_id ON sensitive_approvals (tool_call_id);

CREATE INDEX IF NOT EXISTS idx_process_logs_request_stage ON business_process_logs (request_id, stage);
CREATE INDEX IF NOT EXISTS idx_process_logs_created_at ON business_process_logs (created_at);

CREATE INDEX IF NOT EXISTS idx_operation_logs_request_id ON operation_logs (request_id);
CREATE INDEX IF NOT EXISTS idx_operation_logs_event_created ON operation_logs (event_type, created_at);
CREATE INDEX IF NOT EXISTS idx_operation_logs_created_at ON operation_logs (created_at);

CREATE INDEX IF NOT EXISTS idx_module_io_test_module_case ON module_io_test_logs (module_name, test_case_id);
CREATE INDEX IF NOT EXISTS idx_log_archives_type_time ON log_archives (archive_type, start_time, end_time);
