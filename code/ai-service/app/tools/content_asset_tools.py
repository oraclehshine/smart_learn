from uuid import uuid4

from app.schemas.tool import ToolResult
from app.tools.base import BaseTool


class GetContentAssetTool(BaseTool):
    """内容资源索引查询 Tool 占位实现。

    根据数据库设计，视频/文案正文在 OSS 中，数据库只存 content_assets 索引。
    后续这里应通过 ContentAssetRepository 查询 bucket_name、object_key、摘要等信息。
    """

    name = "get_content_asset"
    is_sensitive = False

    def run(self, arguments: dict) -> ToolResult:
        # 骨架阶段仅回传 asset_id，等待 Repository 接入真实数据库查询。
        return ToolResult(
            tool_call_id=str(uuid4()),
            tool_name=self.name,
            success=True,
            status="executed",
            data={"asset_id": arguments.get("asset_id")},
            metadata={"is_sensitive": self.is_sensitive},
        )
