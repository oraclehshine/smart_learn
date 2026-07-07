"""Math knowledge retrieval tools — RAG from local markdown knowledge base."""

from uuid import uuid4

from app.schemas.tool import ToolError, ToolResult
from app.storage.knowledge_loader import get_knowledge_base
from app.tools.base import BaseTool


class KnowledgeRetrievalTool(BaseTool):
    """Local knowledge base RAG retrieval tool.

    Searches the math knowledge markdown files in data/knowledge/ using
    keyword matching across chunked content. Returns the most relevant
    chunks with source attribution for use in LLM prompt context.

    This tool is the primary knowledge source for the MathAgent — it
    retrieves structured Chinese high school math content (definitions,
    formulas, theorems, examples) from the local knowledge base.
    """

    name = "knowledge_retrieval"
    is_sensitive = False

    def run(self, arguments: dict) -> ToolResult:
        query = str(arguments.get("query", "")).strip()
        if not query:
            return ToolResult(
                tool_call_id=str(uuid4()),
                tool_name=self.name,
                success=False,
                status="failed",
                error=ToolError(code="INVALID_ARGUMENT", message="query is required", retryable=False),
                metadata={"is_sensitive": self.is_sensitive},
            )

        top_k = int(arguments.get("top_k", 5))
        max_chars = int(arguments.get("max_chars", 4000))
        mode = arguments.get("mode", "context")  # "context" | "chunks" | "docs"

        kb = get_knowledge_base()

        if mode == "chunks":
            chunks = kb.search_chunks(query, top_k=top_k)
            return ToolResult(
                tool_call_id=str(uuid4()),
                tool_name=self.name,
                success=True,
                status="executed",
                data={
                    "query": query,
                    "mode": "chunks",
                    "chunks": chunks,
                    "total_docs": len(kb.docs),
                },
                metadata={"is_sensitive": self.is_sensitive, "data_source": "local_knowledge"},
            )

        if mode == "docs":
            docs = kb.search(query, top_k=top_k)
            return ToolResult(
                tool_call_id=str(uuid4()),
                tool_name=self.name,
                success=True,
                status="executed",
                data={
                    "query": query,
                    "mode": "docs",
                    "documents": [
                        {"title": d.title, "filename": d.filename, "content_preview": d.content[:300]}
                        for d in docs
                    ],
                    "total_docs": len(kb.docs),
                },
                metadata={"is_sensitive": self.is_sensitive, "data_source": "local_knowledge"},
            )

        # Default mode: "context" — build a compact RAG context string
        context_str = kb.build_context(query, max_chars=max_chars)
        related_docs = kb.search(query, top_k=3)

        return ToolResult(
            tool_call_id=str(uuid4()),
            tool_name=self.name,
            success=True,
            status="executed",
            data={
                "query": query,
                "mode": "context",
                "context": context_str,
                "context_length": len(context_str),
                "related_documents": [
                    {"title": d.title, "filename": d.filename} for d in related_docs
                ],
                "total_docs": len(kb.docs),
            },
            metadata={"is_sensitive": self.is_sensitive, "data_source": "local_knowledge"},
        )
