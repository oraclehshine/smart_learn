from abc import ABC, abstractmethod


class BaseAgent(ABC):
    """Agent 抽象基类。

    Agent 是“任务规划与调度层”，负责根据意图组织执行步骤。
    它不应该直接拼 SQL、不应该直接操作 OSS，也不应该绕过敏感操作保护。
    具体底层动作交给 Skills 和 Tools 完成。
    """

    name: str

    @abstractmethod
    def run(self, context: dict) -> dict:
        raise NotImplementedError
