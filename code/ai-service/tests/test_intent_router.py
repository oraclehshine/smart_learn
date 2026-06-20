"""小模型意图分类与 Agent 路由的数学/非数学边界测试。"""

from app.intent.router import IntentRouter
from app.intent.small_model_client import SmallModelIntentClient


def test_math_lesson_plan_intent_routes_to_math_agent():
    """同时包含“数学”和“教案”时，领域路由应优先进入 MathAgent。"""

    result = SmallModelIntentClient().recognize("请生成一份数学教案")

    assert result.intent_type == "math_lesson_plan_generation"
    assert IntentRouter().resolve_agent_name(result) == "math_agent"


def test_non_math_lesson_plan_still_routes_to_lesson_plan_agent():
    """普通学科教案仍使用原 LessonPlanAgent，不能被数学规则扩大匹配。"""

    result = SmallModelIntentClient().recognize("请生成一份语文教案")

    assert IntentRouter().resolve_agent_name(result) == "lesson_plan_agent"


def test_math_knowledge_request_routes_to_math_agent():
    """明确的数学概念请求应识别为数学知识学习意图。"""

    result = SmallModelIntentClient().recognize("讲解一元二次方程知识点")

    assert result.intent_type == "math_knowledge_learning"
    assert IntentRouter().resolve_agent_name(result) == "math_agent"


def test_non_math_knowledge_request_does_not_route_to_math_agent():
    """“知识点”本身不是数学关键词，语文请求应由通用 Agent 兜底。"""

    result = SmallModelIntentClient().recognize("讲解语文文言文知识点")

    assert IntentRouter().resolve_agent_name(result) == "general_learning_agent"
