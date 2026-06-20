from app.skills.base import BaseSkill
from app.skills.lesson_plan_generation import LessonPlanGenerationSkill
from app.skills.math_knowledge_websearch import MathKnowledgeWebSearchSkill
from app.skills.paper_generation import PaperGenerationSkill

_SKILLS: dict[str, BaseSkill] = {
    PaperGenerationSkill.name: PaperGenerationSkill(),
    LessonPlanGenerationSkill.name: LessonPlanGenerationSkill(),
    MathKnowledgeWebSearchSkill.name: MathKnowledgeWebSearchSkill(),
}


def get_skill(name: str) -> BaseSkill:
    # Skill 注册表负责把 Agent 的业务意图映射到具体 Skill 实例。
    # 新增 Skill 时，只需要实现类并注册到这里。
    return _SKILLS[name]
