-- V6: 考试模板表 + 新高考数学种子数据

CREATE TABLE exam_templates (
    id                UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    exam_type         VARCHAR(32) NOT NULL,
    variant           VARCHAR(32) NOT NULL DEFAULT 'default',
    grade             VARCHAR(32),
    subject           VARCHAR(64) NOT NULL DEFAULT 'math',
    template_json     JSONB NOT NULL,
    knowledge_point_ids JSONB NOT NULL,
    is_active         BOOLEAN DEFAULT true,
    version           VARCHAR(16) DEFAULT '1.0',
    created_at        TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at        TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE UNIQUE INDEX uq_exam_templates_type_var ON exam_templates(exam_type, variant);

-- 新高考数学 I/II 卷模板
INSERT INTO exam_templates (id, exam_type, variant, grade, subject, template_json, knowledge_point_ids, version) VALUES
(
    'b0000000-0000-0000-0000-000000000001',
    'gaokao',
    'new_gaokao',
    '高三',
    'math',
    '{
        "exam_type": "gaokao",
        "variant": "new_gaokao",
        "total_score": 150,
        "time_limit_minutes": 120,
        "sections": [
            {"name": "单项选择题", "type": "choice",       "count": 8, "score_per": 5,                    "total": 40},
            {"name": "多项选择题", "type": "multi_choice", "count": 3, "score_per": 6,                    "total": 18},
            {"name": "填空题",     "type": "fill_blank",   "count": 3, "score_per": 5,                    "total": 15},
            {"name": "解答题",     "type": "short_answer", "count": 5, "score_per": [13,15,15,17,17],     "total": 77}
        ],
        "difficulty_distribution": {"basic": 0.3, "medium": 0.4, "hard": 0.3}
    }'::jsonb,
    '[
        "a0000000-0000-0000-0000-000000000001",
        "a0000000-0000-0000-0000-000000000002",
        "a0000000-0000-0000-0000-000000000003",
        "a0000000-0000-0000-0000-000000000004",
        "a0000000-0000-0000-0000-000000000005",
        "a0000000-0000-0000-0000-000000000006",
        "a0000000-0000-0000-0000-000000000007",
        "a0000000-0000-0000-0000-000000000008",
        "a0000000-0000-0000-0000-000000000009",
        "a0000000-0000-0000-0000-000000000010"
    ]'::jsonb,
    '1.0'
);
