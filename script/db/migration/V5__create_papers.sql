-- V5: 试卷索引表（半成品，内容存 MinIO，PG 只存索引和描述）

CREATE TABLE papers (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title               VARCHAR(256) NOT NULL,
    description         TEXT,
    subject             VARCHAR(64) NOT NULL DEFAULT 'math',
    grade               VARCHAR(32),
    exam_type           VARCHAR(32),
    total_score         INTEGER NOT NULL,
    time_limit_minutes  INTEGER,
    bucket_name         VARCHAR(128) NOT NULL,
    object_key_json     VARCHAR(512) NOT NULL,
    object_key_answer_json VARCHAR(512) NOT NULL,
    object_key_markdown VARCHAR(512),
    question_ids        UUID[] NOT NULL,
    knowledge_coverage  JSONB,
    difficulty_distribution JSONB,
    llm_generated_count INTEGER DEFAULT 0,
    status              VARCHAR(16) DEFAULT 'saved',
    created_by          VARCHAR(64),
    created_at          TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT now(),
    deleted_at          TIMESTAMPTZ
);
CREATE INDEX idx_papers_created_by ON papers(created_by, created_at);
CREATE INDEX idx_papers_exam_type ON papers(exam_type);
CREATE INDEX idx_papers_status ON papers(status);
