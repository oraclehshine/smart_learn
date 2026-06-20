from app.schemas.intent import IntentRecognitionResult, RouteAdvice


class SmallModelIntentClient:
    """轻量级意图识别小模型客户端。

    该层只负责“分类和路由建议”，不直接执行业务。
    当前版本使用关键词规则模拟小模型输出，方便骨架先跑通。
    后续接入真实模型时，只需要保持 IntentRecognitionResult 输出结构稳定。
    """

    def recognize(self, prompt: str) -> IntentRecognitionResult:
        """识别请求所属业务意图，并返回置信度和 Agent 路由建议。

        当前实现是可替换的规则基线，不负责生成答案。判断顺序有意先识别数学领域，
        再区分组卷、教案和知识学习，否则“数学教案”会被后面的通用“教案”规则提前
        路由到 LessonPlanAgent，绕过 MathAgent 的领域调度。
        """

        # 英文关键词统一转小写；中文比较继续使用原始 prompt，避免无意义的转换。
        lowered = prompt.lower()

        # 这里只保留能较明确表达数学领域的词。没有加入“知识点”“公式”“解题”等
        # 跨学科高频词，防止“语文知识点”等请求被误判为数学任务。
        math_keywords = (
            "数学",
            "算术",
            "方程",
            "不等式",
            "函数",
            "几何",
            "代数",
            "数列",
            "集合",
            "概率",
            "统计",
            "微积分",
            "导数",
            "极限",
            "矩阵",
            "向量",
            "三角函数",
        )
        # 单独支持英文 math，便于 API 测试和中英文混合提问。
        is_math_request = any(keyword in prompt for keyword in math_keywords) or "math" in lowered

        # 数学领域请求优先进入 MathAgent，再由 MathAgent 调度具体 Skill。
        if is_math_request:
            if "组卷" in prompt or "试卷" in prompt or "paper" in lowered:
                intent_type = "math_paper_generation"
                reason = "prompt asks for math paper generation"
            elif "教案" in prompt or "lesson" in lowered:
                intent_type = "math_lesson_plan_generation"
                reason = "prompt asks for math lesson plan generation"
            else:
                intent_type = "math_knowledge_learning"
                reason = "prompt asks for math teaching or learning support"

            return IntentRecognitionResult(
                intent_type=intent_type,
                confidence=0.9,
                route_advice=RouteAdvice(target_agent="math_agent", fallback_agent="general_learning_agent"),
                reason=reason,
            )

        # 以下规则只处理非数学请求；数学请求已在上方返回，确保领域 Agent 优先。
        if "组卷" in prompt or "试卷" in prompt or "paper" in lowered:
            return IntentRecognitionResult(
                intent_type="paper_generation",
                confidence=0.9,
                route_advice=RouteAdvice(target_agent="paper_generation_agent", fallback_agent="general_learning_agent"),
                reason="prompt asks for paper generation",
            )

        if "教案" in prompt or "lesson" in lowered:
            return IntentRecognitionResult(
                intent_type="lesson_plan_generation",
                confidence=0.9,
                route_advice=RouteAdvice(target_agent="lesson_plan_agent", fallback_agent="general_learning_agent"),
                reason="prompt asks for lesson plan generation",
            )

        # 没有命中确定意图时降低置信度并路由到通用 Agent，不臆测具体业务操作。
        return IntentRecognitionResult(
            intent_type="unknown",
            confidence=0.4,
            route_advice=RouteAdvice(target_agent="general_learning_agent", need_clarification=False),
            reason="fallback intent",
        )
