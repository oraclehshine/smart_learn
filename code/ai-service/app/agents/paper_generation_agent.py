from app.agents.base import BaseAgent
from app.skills.registry import get_skill


class PaperGenerationAgent(BaseAgent):
    """组卷 Agent。

    负责接收 paper_generation 意图，并调度组卷 Skill。
    后续可在这里加入组卷步骤规划，例如题型分布、难度分层、知识点覆盖等。
    """

    name = "paper_generation_agent"

    def run(self, context: dict) -> dict:
        # 调用组卷 Skill，保持 Agent 只做调度。
        skill = get_skill("paper_generation")
        return skill.execute(context)
