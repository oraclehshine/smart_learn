from app.agents.base import BaseAgent
from app.skills.registry import get_skill


class GeneralLearningAgent(BaseAgent):
    """默认兜底 Agent。

    当意图识别置信度较低，或没有匹配到专用 Agent 时进入这里。
    当前为了保持最小可运行，暂时复用教案生成 Skill。
    后续可以改成澄清问题、通用问答或学习建议。
    """

    name = "general_learning_agent"

    def run(self, context: dict) -> dict:
        # 骨架阶段复用一个已有 Skill，确保主流程能返回结果。
        skill = get_skill("lesson_plan_generation")
        return skill.execute(context)
