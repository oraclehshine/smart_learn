"""Math knowledge base loader for RAG.

Loads all .md files from data/knowledge/ and provides title-based lookup,
full-text keyword search, and chunked retrieval for the MathAgent.
"""

import re
from pathlib import Path
from functools import lru_cache


KNOWLEDGE_DIR = Path("data/knowledge")

# CJK Unicode range for character-level matching
_CJK_RE = re.compile(r"[一-鿿㐀-䶿]")


def _tokenize(query: str) -> list[str]:
    """Split query into search terms.

    For Latin text, splits by whitespace. For CJK text, also emits
    individual characters and bigrams so that queries like "二次函数"
    match content containing "函数" + "二次".
    """
    tokens = query.lower().split()
    for token in list(tokens):
        if _CJK_RE.search(token):
            # emit each character individually
            for ch in token:
                if _CJK_RE.match(ch):
                    tokens.append(ch)
            # emit bigrams for better precision
            for i in range(len(token) - 1):
                if _CJK_RE.match(token[i]) and _CJK_RE.match(token[i + 1]):
                    tokens.append(token[i:i + 2])
    return tokens


class KnowledgeDoc:
    __slots__ = ("filename", "title", "content", "chunks")

    def __init__(self, filename: str, title: str, content: str):
        self.filename = filename
        self.title = title
        self.content = content
        self.chunks: list[str] = []

    def chunk_by_headings(self) -> list[str]:
        """Split content by ### headings into retrievable chunks."""
        if self.chunks:
            return self.chunks
        parts = re.split(r"\n(?=### )", self.content)
        self.chunks = [p.strip() for p in parts if p.strip()]
        return self.chunks


class KnowledgeBase:
    def __init__(self, knowledge_dir: str | Path = KNOWLEDGE_DIR):
        self.dir = Path(knowledge_dir)
        self.docs: list[KnowledgeDoc] = []
        self._title_index: dict[str, KnowledgeDoc] = {}
        self._loaded = False

    def load(self) -> list[KnowledgeDoc]:
        if self._loaded:
            return self.docs
        if not self.dir.exists():
            return []
        for f in sorted(self.dir.glob("*.md")):
            if f.name == "README.md":
                continue
            content = f.read_text(encoding="utf-8")
            title = self._extract_title(content) or f.stem
            doc = KnowledgeDoc(f.name, title, content)
            doc.chunk_by_headings()
            self.docs.append(doc)
            self._title_index[title] = doc
            # also index by filename stem
            stem = f.stem
            if stem not in self._title_index:
                self._title_index[stem] = doc
        self._loaded = True
        return self.docs

    def _extract_title(self, content: str) -> str | None:
        m = re.match(r"^#\s+(.+)$", content, re.MULTILINE)
        return m.group(1).strip() if m else None

    def list_titles(self) -> list[str]:
        self.load()
        return [doc.title for doc in self.docs]

    def get_by_title(self, title: str) -> KnowledgeDoc | None:
        self.load()
        return self._title_index.get(title)

    def search(self, query: str, top_k: int = 5) -> list[KnowledgeDoc]:
        """Keyword search with CJK-aware tokenization. Returns top_k matches."""
        self.load()
        keywords = _tokenize(query)
        scored: list[tuple[int, KnowledgeDoc]] = []
        for doc in self.docs:
            text = (doc.title + " " + doc.content).lower()
            # Weight bigrams higher: they indicate consecutive character matches
            score = sum(
                (3 if len(kw) >= 2 and _CJK_RE.match(kw) else 1) * text.count(kw)
                for kw in keywords
            )
            if score > 0:
                scored.append((score, doc))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [doc for _, doc in scored[:top_k]]

    def search_chunks(self, query: str, top_k: int = 5) -> list[dict]:
        """Search across chunked content with CJK-aware tokenization."""
        self.load()
        keywords = _tokenize(query)
        results: list[dict] = []
        for doc in self.docs:
            for i, chunk in enumerate(doc.chunks):
                text = chunk.lower()
                score = sum(
                    (3 if len(kw) >= 2 and _CJK_RE.match(kw) else 1) * text.count(kw)
                    for kw in keywords
                )
                if score > 0:
                    # use heading line as chunk title
                    heading_match = re.match(r"^###\s+(.+)", chunk)
                    heading = heading_match.group(1) if heading_match else f"Chunk {i+1}"
                    results.append({
                        "score": score,
                        "source": doc.title,
                        "filename": doc.filename,
                        "heading": heading,
                        "content": chunk,
                    })
        results.sort(key=lambda x: x["score"], reverse=True)
        return results[:top_k]

    def build_context(self, query: str, max_chars: int = 4000) -> str:
        """Build a RAG context string from the most relevant chunks."""
        results = self.search_chunks(query, top_k=8)
        if not results:
            return ""
        parts: list[str] = []
        total = 0
        for r in results:
            snippet = f"## {r['heading']} (来源: {r['source']})\n\n{r['content']}"
            if total + len(snippet) > max_chars:
                remaining = max_chars - total
                if remaining > 200:
                    parts.append(snippet[:remaining] + "\n...")
                break
            parts.append(snippet)
            total += len(snippet)
        return "\n\n---\n\n".join(parts)


@lru_cache
def get_knowledge_base() -> KnowledgeBase:
    kb = KnowledgeBase()
    kb.load()
    return kb
