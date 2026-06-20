from app.schemas.intent import PromptExtractionResult


class PromptExtractor:
    """意图识别前的提示词抽取器。

    设计目的：
    用户请求可能包含附件描述、历史上下文、无关寒暄等内容。
    小模型做意图识别时不一定需要全部内容，所以先抽取核心提示词，
    再交给 SmallModelIntentClient 识别。

    当前版本是最小占位实现，后续可以增强为：
    - 提取关键词；
    - 合并 OSS 内容摘要；
    - 压缩历史对话；
    - 提取 asset_ids 等资源索引。
    """

    def extract(self, raw_prompt: str, context: dict | None = None) -> PromptExtractionResult:
        context = context or {}
        return PromptExtractionResult(
            raw_prompt=raw_prompt,
            extracted_prompt=raw_prompt.strip(),
            keywords=[],
            related_asset_ids=context.get("asset_ids", []),
        )
