import json
from pathlib import Path


class FileStore:
    def __init__(self, base_dir: str = "data/files"):
        self.base = Path(base_dir)

    def _resolve(self, category: str, name: str) -> Path:
        return self.base / category / name

    def _ensure_parent(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)

    def save_markdown(self, category: str, name: str, content: str) -> Path:
        path = self._resolve(category, f"{name}.md")
        self._ensure_parent(path)
        path.write_text(content, encoding="utf-8")
        return path

    def read_markdown(self, category: str, name: str) -> str:
        return self._resolve(category, f"{name}.md").read_text(encoding="utf-8")

    def save_json(self, category: str, name: str, data: dict | list) -> Path:
        path = self._resolve(category, f"{name}.json")
        self._ensure_parent(path)
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        return path

    def read_json(self, category: str, name: str) -> dict | list:
        return json.loads(self._resolve(category, f"{name}.json").read_text(encoding="utf-8"))

    def list_files(self, category: str) -> list[Path]:
        dir_path = self.base / category
        if not dir_path.exists():
            return []
        return sorted(dir_path.iterdir())

    def exists(self, category: str, name: str, suffix: str = ".md") -> bool:
        return self._resolve(category, f"{name}{suffix}").exists()

    def delete(self, category: str, name: str) -> None:
        for suffix in (".md", ".json"):
            path = self._resolve(category, f"{name}{suffix}")
            if path.exists():
                path.unlink()
