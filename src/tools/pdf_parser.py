from __future__ import annotations

from pathlib import Path

from src.schemas.state import SourceDocument
from src.utils.io import read_text_file, short_text

try:
    import fitz
except Exception:
    fitz = None


def parse_document_file(path: Path) -> SourceDocument:
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        title, content = _parse_pdf(path)
        doc_type = "pdf"
    else:
        content = read_text_file(path)
        title = _guess_title(path, content)
        doc_type = suffix.lstrip(".") or "text"

    source_id = _make_source_id(path)
    return SourceDocument(
        source_id=source_id,
        title=title,
        content=content,
        path=str(path),
        metadata={"doc_type": doc_type, "preview": short_text(content, 160)},
    )


def _parse_pdf(path: Path) -> tuple[str, str]:
    if fitz is None:
        return path.stem, "PyMuPDF 未安装，暂时无法解析 PDF 内容。"

    text_parts: list[str] = []
    title = path.stem
    with fitz.open(path) as doc:
        for page in doc:
            page_text = page.get_text("text")
            if page_text:
                text_parts.append(page_text.strip())
        if doc.metadata and doc.metadata.get("title"):
            title = doc.metadata["title"]

    content = "\n".join(part for part in text_parts if part).strip()
    if not content:
        content = f"{path.name} 没有抽取到文本，请检查 PDF 是否为扫描件。"
    return title, content


def _guess_title(path: Path, content: str) -> str:
    for line in content.splitlines():
        line = line.strip().lstrip("#").strip()
        if line:
            return line[:120]
    return path.stem


def _make_source_id(path: Path) -> str:
    safe = path.stem.lower().replace(" ", "_").replace("-", "_")
    return safe[:24]
