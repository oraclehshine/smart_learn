"""MathAgent 对数学知识学习任务的 Skill 调度测试。"""

from app.agents.math_agent import MathAgent


def test_math_agent_uses_websearch_skill_for_knowledge_learning(monkeypatch):
    """math_knowledge_learning 应且只应执行一次数学 WebSearch Skill。"""

    calls = []

    class FakeSkill:
        """记录执行上下文的轻量替身，隔离真实搜索、LLM 和数据库调用。"""

        def execute(self, context: dict) -> dict:
            calls.append(context)
            return {"skill": "math_knowledge_websearch"}

    # 替换 MathAgent 模块实际引用的 get_skill，验证 Agent 选择的注册名称是否正确。
    monkeypatch.setattr(
        "app.agents.math_agent.get_skill",
        lambda name: FakeSkill() if name == "math_knowledge_websearch" else None,
    )

    result = MathAgent().run(
        {
            "query_text": "讲解一元二次方程",
            "intent": {"intent_type": "math_knowledge_learning"},
        }
    )

    assert result == {"skill": "math_knowledge_websearch"}
    assert len(calls) == 1
