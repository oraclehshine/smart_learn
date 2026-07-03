-- V3: 知识点表 + 高考数学一级模块种子数据

CREATE TABLE knowledge_points (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name            VARCHAR(128) NOT NULL,
    subject         VARCHAR(64) NOT NULL DEFAULT 'math',
    parent_id       UUID REFERENCES knowledge_points(id),
    level           SMALLINT NOT NULL DEFAULT 1,
    sort_order      SMALLINT DEFAULT 0,
    keywords        JSONB,
    metadata        JSONB,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    deleted_at      TIMESTAMPTZ
);
CREATE INDEX idx_kp_subject_level ON knowledge_points(subject, level);
CREATE INDEX idx_kp_parent ON knowledge_points(parent_id);

-- 高考数学一级模块种子数据
INSERT INTO knowledge_points (id, name, subject, level, sort_order, keywords) VALUES
    ('a0000000-0000-0000-0000-000000000001', '集合与逻辑',      'math', 1, 1,  '["集合","交集","并集","补集","充要条件","命题"]'),
    ('a0000000-0000-0000-0000-000000000002', '复数',              'math', 1, 2,  '["复数","共轭","模","实部","虚部","复平面"]'),
    ('a0000000-0000-0000-0000-000000000003', '函数与导数',        'math', 1, 3,  '["函数","单调性","奇偶性","极值","零点","导数","切线","不等式证明"]'),
    ('a0000000-0000-0000-0000-000000000004', '三角函数',          'math', 1, 4,  '["三角函数","正弦","余弦","正切","恒等变换","解三角形","图像"]'),
    ('a0000000-0000-0000-0000-000000000005', '数列',              'math', 1, 5,  '["数列","等差数列","等比数列","递推","通项","求和","裂项","错位相减"]'),
    ('a0000000-0000-0000-0000-000000000006', '平面向量',          'math', 1, 6,  '["向量","数量积","模长","夹角","平行","垂直","投影"]'),
    ('a0000000-0000-0000-0000-000000000007', '立体几何',          'math', 1, 7,  '["立体几何","线面关系","二面角","空间向量","体积","表面积","外接球"]'),
    ('a0000000-0000-0000-0000-000000000008', '解析几何',          'math', 1, 8,  '["解析几何","圆锥曲线","椭圆","双曲线","抛物线","直线与圆","弦长","离心率"]'),
    ('a0000000-0000-0000-0000-000000000009', '概率统计',          'math', 1, 9,  '["概率","统计","古典概型","分布列","期望","方差","正态分布","独立性检验"]'),
    ('a0000000-0000-0000-0000-000000000010', '排列组合与二项式',  'math', 1, 10, '["排列","组合","二项式定理","计数原理","二项式系数"]');
