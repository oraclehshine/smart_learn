from app.agents.base import BaseAgent
from app.agents.general_learning_agent import GeneralLearningAgent
from app.agents.lesson_plan_agent import LessonPlanAgent
from app.agents.math_agent import MathAgent
from app.agents.paper_generation_agent import PaperGenerationAgent

# Agent 实例在进程启动时统一创建。当前 Agent 不保存单次请求状态，因此可以安全复用；
# 若后续 Agent 增加可变会话状态，应改为注册工厂而不是共享实例。
_AGENTS: dict[str, BaseAgent] = {
    GeneralLearningAgent.name: GeneralLearningAgent(),
    MathAgent.name: MathAgent(),
    PaperGenerationAgent.name: PaperGenerationAgent(),
    LessonPlanAgent.name: LessonPlanAgent(),
}


def get_agent(name: str) -> BaseAgent:
    """按路由名称获取 Agent，未知名称统一返回通用学习 Agent。"""

    # 注册表是意图路由与具体 Agent 实例之间的唯一入口。未命中时返回兜底 Agent，
    # 保证低置信度、旧版本路由名称或异常模型输出不会直接造成请求失败。
    return _AGENTS.get(name) or _AGENTS[GeneralLearningAgent.name]
