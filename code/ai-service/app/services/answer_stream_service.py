class AnswerStreamService:
    """流式回答服务占位。

    后续如果接口支持 SSE/WebSocket 流式输出，可以在这里生成 answer_chunks，
    并把每个 chunk 写入数据库。
    """

    def stream_chunks(self, text: str):
        for index, chunk in enumerate(text.split()):
            yield {"chunk_index": index, "delta": chunk, "is_final": False}
