from app.guard.approval_service import ToolGuard
from app.skills.base import BaseSkill
from app.tools.registry import get_tool


class PaperGenerationSkill(BaseSkill):
    """组卷 Skill。

    当前版本调用通用文档生成 Tool 返回占位结果。
    后续可在这里组合题库查询、题目筛选、难度控制、答案解析生成等 Tools。
    """

    name = "paper_generation"

    def execute(self, context: dict) -> dict:
        # 通过 ToolGuard 调用 Tool，保证未来敏感 Tool 自动进入授权流程。
        tool = get_tool("generate_document")
        return ToolGuard().run_tool(tool, {"kind": "paper", "context": context}).model_dump()
