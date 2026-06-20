from app.guard.approval_service import ToolGuard
from app.skills.base import BaseSkill
from app.tools.registry import get_tool


class LessonPlanGenerationSkill(BaseSkill):
    """教案生成 Skill。

    当前版本只调用 generate_document 示例 Tool。
    后续可以扩展为：
    1. 根据 asset_ids 查询视频/文案索引；
    2. 读取内容摘要；
    3. 调用模型生成教案结构；
    4. 将结果写入 OSS 或数据库索引。
    """

    name = "lesson_plan_generation"

    def execute(self, context: dict) -> dict:
        # 所有 Tool 调用都通过 ToolGuard，统一处理敏感操作授权。
        tool = get_tool("generate_document")
        return ToolGuard().run_tool(tool, {"kind": "lesson_plan", "context": context}).model_dump()
