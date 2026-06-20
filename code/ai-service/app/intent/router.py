from app.schemas.intent import IntentRecognitionResult


class IntentRouter:
    """意图到 Agent 的路由器。

    小模型输出的 target_agent 不一定永远可信。
    因此这里集中处理置信度阈值、fallback_agent、澄清流程等路由规则。
    """

    def resolve_agent_name(self, result: IntentRecognitionResult) -> str:
        # 低置信度时优先走 fallback，避免错误进入高风险或强业务 Agent。
        if result.confidence < 0.6 and result.route_advice.fallback_agent:
            return result.route_advice.fallback_agent
        return result.route_advice.target_agent
