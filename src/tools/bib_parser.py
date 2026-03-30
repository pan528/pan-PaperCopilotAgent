from __future__ import annotations

import re
from pathlib import Path

from src.schemas.state import SourceDocument


ENTRY_PATTERN = re.compile(r"@(\w+)\s*\{\s*([^,]+)\s*,(.*?)\n\}", re.DOTALL)
FIELD_PATTERN = re.compile(r"(\w+)\s*=\s*[\{\"](.+?)[\}\"]\s*,?", re.DOTALL)


def parse_bib_file(path: Path) -> list[SourceDocument]:
    raw_text = path.read_text(encoding="utf-8")
    documents: list[SourceDocument] = []

    for index, match in enumerate(ENTRY_PATTERN.finditer(raw_text), start=1):
        entry_type, citation_key, body = match.groups()
        fields = {key.lower(): _clean(value) for key, value in FIELD_PATTERN.findall(body)}
        title = fields.get("title", citation_key)
        authors = fields.get("author", "Unknown")
        year = fields.get("year", "Unknown")
        abstract = fields.get("abstract", "")
        venue = fields.get("journal") or fields.get("booktitle") or "Unknown venue"
        content = (
            f"Title: {title}\n"
            f"Authors: {authors}\n"
            f"Year: {year}\n"
            f"Venue: {venue}\n"
            f"Abstract: {abstract}\n"
            f"Citation Key: {citation_key}"
        )
        documents.append(
            SourceDocument(
                source_id=f"bib_{index}",
                title=title,
                content=content,
                path=str(path),
                metadata={
                    "doc_type": entry_type.lower(),
                    "citation_key": citation_key,
                    "year": year,
                    "authors": authors,
                    "venue": venue,
                    "abstract": abstract,
                    "title": title,
                    "raw_bibtex": _build_raw_bibtex(entry_type, citation_key, fields),
                },
            )
        )
    return documents


def _build_raw_bibtex(entry_type: str, citation_key: str, fields: dict[str, str]) -> str:
    ordered_keys = ["title", "author", "year", "journal", "booktitle", "abstract"]
    lines = [f"@{entry_type}{{{citation_key},"]
    used = set()
    for key in ordered_keys:
        if key in fields:
            lines.append(f"  {key}={{ {fields[key]} }},")
            used.add(key)
    for key, value in fields.items():
        if key in used:
            continue
        lines.append(f"  {key}={{ {value} }},")
    if len(lines) > 1:
        lines[-1] = lines[-1].rstrip(",")
    lines.append("}")
    return "\n".join(lines)


def _clean(value: str) -> str:
    return " ".join(value.replace("\n", " ").split())
