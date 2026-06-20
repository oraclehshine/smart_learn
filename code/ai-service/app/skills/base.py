from abc import ABC, abstractmethod


class BaseSkill(ABC):
    """Skill 抽象基类。

    Skill 是“业务流程层”，负责把一个业务能力拆成若干 Tool 调用。
    比如“生成教案”可能需要读取 OSS 索引、提取视频摘要、调用模型、保存结果。
    Skill 不直接绕过 ToolGuard，所有 Tool 调用都应先经过敏感操作判断。
    """

    name: str

    @abstractmethod
    def execute(self, context: dict) -> dict:
        raise NotImplementedError
