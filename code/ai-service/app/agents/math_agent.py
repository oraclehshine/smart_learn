from app.agents.base import BaseAgent
from app.skills.registry import get_skill


class MathAgent(BaseAgent):
    """数学教学与学习 Agent。

    该 Agent 统一承接数学领域的教学、学习、知识点讲解、组卷和教案需求，
    再根据意图识别结果选择合适的 Skill。当前已接入：

    - math_knowledge_websearch：数学知识点检索与结构化学习文档；
    - lesson_plan_generation：数学教案生成；
    - paper_generation：数学试卷生成。

    后续新增数学题目解析、学情分析等 Skill 时，继续在这里扩展调度规则。
    """

    name = "math_agent"

    def run(self, context: dict) -> dict:
        """根据数学任务意图选择并执行对应 Skill。

        ``context`` 由上游查询服务组装，其中 ``intent.intent_type`` 来自小模型意图
        识别结果。Agent 只负责选择 Skill，不直接调用 Tavily、LLM 或数据库，从而
        保持“Agent 调度、Skill 编排、Tool 执行”的职责边界。

        未识别出细分数学意图时采用知识学习 Skill 兜底，使新增数学问法仍能得到
        可用回答；它不同于系统级 ``general_learning_agent`` 兜底，因为请求在进入
        本 Agent 前已经被识别为数学领域。
        """

        # 使用链式 get 兼容尚未注入 intent 的开发/测试上下文，避免骨架阶段直接报错。
        intent_type = context.get("intent", {}).get("intent_type", "")

        # 教案和组卷都有专门的业务编排；其余数学学习任务走知识检索与文档生成链路。
        if intent_type == "math_lesson_plan_generation":
            skill_name = "lesson_plan_generation"
        elif intent_type == "math_paper_generation":
            skill_name = "paper_generation"
        else:
            # 数学知识点讲解、学习、搜索以及暂未细分的数学任务，
            # 当前统一交给数学知识点 WebSearch Skill 处理。
            skill_name = "math_knowledge_websearch"

        # 通过 Skill Registry 获取实例，避免 MathAgent 与具体实现类直接耦合，也便于测试替换。
        return get_skill(skill_name).execute(context)
