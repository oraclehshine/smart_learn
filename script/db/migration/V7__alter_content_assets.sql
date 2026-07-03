-- V7: content_assets 增加知识点关联字段

ALTER TABLE content_assets ADD COLUMN IF NOT EXISTS knowledge_point_ids UUID[] DEFAULT '{}';
CREATE INDEX IF NOT EXISTS idx_content_assets_kp ON content_assets USING GIN (knowledge_point_ids);
