from __future__ import annotations

import re
from pathlib import Path


def read_text_file(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore")


def ensure_dir(path: str | Path) -> Path:
    target = Path(path)
    target.mkdir(parents=True, exist_ok=True)
    return target


def short_text(text: str, limit: int = 200) -> str:
    compact = " ".join(text.split())
    if len(compact) <= limit:
        return compact
    return compact[: limit - 3] + "..."


def slugify(text: str) -> str:
    safe = re.sub(r"[^a-zA-Z0-9\u4e00-\u9fff]+", "_", text.strip())
    safe = safe.strip("_")
    return safe or "paper_copilot"


def write_markdown(path: str | Path, content: str) -> str:
    target = Path(path)
    target.write_text(content, encoding="utf-8")
    return str(target.resolve())
