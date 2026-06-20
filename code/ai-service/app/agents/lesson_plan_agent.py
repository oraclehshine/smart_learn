from app.agents.base import BaseAgent
from app.skills.registry import get_skill


class LessonPlanAgent(BaseAgent):
    """教案生成 Agent。

    负责接收 lesson_plan_generation 意图，并调度教案生成 Skill。
    真正生成教案的细节不写在 Agent 里，避免 Agent 变成巨型业务类。
    """

    name = "lesson_plan_agent"

    def run(self, context: dict) -> dict:
        # 调用业务 Skill，由 Skill 决定需要哪些 Tools。
        skill = get_skill("lesson_plan_generation")
        return skill.execute(context)
