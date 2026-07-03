-- V4: 题库表

CREATE TABLE questions (
    id                UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    knowledge_point_id UUID NOT NULL REFERENCES knowledge_points(id),
    question_type     VARCHAR(32) NOT NULL,
    difficulty        VARCHAR(16) NOT NULL,
    content           TEXT NOT NULL,
    answer            JSONB,
    options           JSONB,
    score             INTEGER DEFAULT 0,
    source            VARCHAR(32) DEFAULT 'manual',
    usage_count       INTEGER DEFAULT 0,
    last_used_at      TIMESTAMPTZ,
    metadata          JSONB,
    created_at        TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at        TIMESTAMPTZ NOT NULL DEFAULT now(),
    deleted_at        TIMESTAMPTZ
);
CREATE INDEX idx_questions_kp ON questions(knowledge_point_id);
CREATE INDEX idx_questions_type_diff ON questions(question_type, difficulty);
CREATE INDEX idx_questions_usage ON questions(usage_count, last_used_at);
