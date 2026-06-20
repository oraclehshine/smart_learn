INSERT INTO operation_logs (
    id,
    request_id,
    operator_type,
    operator_id,
    level,
    event_type,
    message,
    detail_json,
    created_at
) VALUES (
    '00000000-0000-0000-0000-000000000001',
    'init_ai_service_schema',
    'system',
    'flyway',
    'info',
    'schema_initialized',
    'AI service database schema initialized.',
    '{"migration": "V1__init_ai_service_schema.sql"}'::jsonb,
    now()
) ON CONFLICT (id) DO NOTHING;

