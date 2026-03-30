from __future__ import annotations

import os
import xml.etree.ElementTree as ET
from html import unescape
from typing import Iterable

from src.schemas.state import SearchHit
from src.utils.io import short_text

try:
    import requests
except Exception:
    requests = None


def search_scholarly_sources(query: str, limit: int = 3) -> dict[str, list[SearchHit]]:
    if not query.strip():
        return {}
    return {
        "Crossref": search_crossref(query, rows=limit),
        "Semantic Scholar": search_semantic_scholar(query, limit=limit),
        "arXiv": search_arxiv(query, max_results=limit),
    }


def search_crossref(query: str, rows: int = 3) -> list[SearchHit]:
    if requests is None:
        return []
    try:
        response = requests.get(
            "https://api.crossref.org/works",
            params={"query": query, "rows": rows},
            timeout=12,
        )
        response.raise_for_status()
        items = response.json().get("message", {}).get("items", [])
        hits: list[SearchHit] = []
        for item in items:
            title = " ".join(item.get("title", [])).strip() or "Untitled"
            authors = ", ".join(
                f"{author.get('family', '')} {author.get('given', '')}".strip()
                for author in item.get("author", [])[:4]
            ) or "Unknown"
            year_parts = item.get("issued", {}).get("date-parts", [["Unknown"]])
            year = str(year_parts[0][0])
            abstract = _clean_abstract(item.get("abstract", ""))
            doi = item.get("DOI", "")
            url = item.get("URL") or (f"https://doi.org/{doi}" if doi else "")
            hits.append(
                SearchHit(
                    title=title,
                    source="Crossref",
                    url=url,
                    year=year,
                    authors=authors,
                    abstract=abstract,
                )
            )
        return hits
    except Exception:
        return []


def search_semantic_scholar(query: str, limit: int = 3) -> list[SearchHit]:
    if requests is None:
        return []
    headers = {}
    api_key = os.getenv("SEMANTIC_SCHOLAR_API_KEY", "").strip()
    if api_key:
        headers["x-api-key"] = api_key
    try:
        response = requests.get(
            "https://api.semanticscholar.org/graph/v1/paper/search",
            params={
                "query": query,
                "limit": limit,
                "fields": "title,year,authors,abstract,url,venue",
            },
            headers=headers,
            timeout=12,
        )
        response.raise_for_status()
        items = response.json().get("data", [])
        hits: list[SearchHit] = []
        for item in items:
            authors = ", ".join(author.get("name", "") for author in item.get("authors", [])[:4]) or "Unknown"
            hits.append(
                SearchHit(
                    title=item.get("title", "Untitled"),
                    source="Semantic Scholar",
                    url=item.get("url", ""),
                    year=str(item.get("year", "Unknown")),
                    authors=authors,
                    abstract=item.get("abstract", ""),
                )
            )
        return hits
    except Exception:
        return []


def search_arxiv(query: str, max_results: int = 3) -> list[SearchHit]:
    if requests is None:
        return []
    try:
        response = requests.get(
            "http://export.arxiv.org/api/query",
            params={
                "search_query": f"all:{query}",
                "start": 0,
                "max_results": max_results,
            },
            timeout=12,
        )
        response.raise_for_status()
        root = ET.fromstring(response.text)
        namespace = {"atom": "http://www.w3.org/2005/Atom"}
        hits: list[SearchHit] = []
        for entry in root.findall("atom:entry", namespace):
            title = (entry.findtext("atom:title", default="Untitled", namespaces=namespace) or "Untitled").strip()
            summary = (entry.findtext("atom:summary", default="", namespaces=namespace) or "").strip()
            published = (entry.findtext("atom:published", default="Unknown", namespaces=namespace) or "Unknown")[:4]
            url = entry.findtext("atom:id", default="", namespaces=namespace) or ""
            authors = ", ".join(
                (author.findtext("atom:name", default="", namespaces=namespace) or "").strip()
                for author in entry.findall("atom:author", namespace)
            ) or "Unknown"
            hits.append(
                SearchHit(
                    title=title,
                    source="arXiv",
                    url=url,
                    year=published,
                    authors=authors,
                    abstract=summary,
                )
            )
        return hits
    except Exception:
        return []


def format_search_results(results: dict[str, list[SearchHit]]) -> str:
    if not results:
        return "当前未执行在线学术检索。"

    lines: list[str] = []
    for source, hits in results.items():
        lines.append(f"## {source}")
        if not hits:
            lines.append("- 无结果或当前环境不可访问。")
            continue
        for index, hit in enumerate(hits, start=1):
            lines.append(
                f"- {index}. {hit.title} | {hit.year} | {hit.authors} | {hit.url or 'No URL'}"
            )
            if hit.abstract:
                lines.append(f"  摘要：{short_text(hit.abstract, 180)}")
    return "\n".join(lines)


def flatten_search_hits(results: dict[str, list[SearchHit]]) -> list[SearchHit]:
    all_hits: list[SearchHit] = []
    for hits in results.values():
        all_hits.extend(hits)
    return all_hits


def _clean_abstract(raw_text: str) -> str:
    text = unescape(raw_text or "")
    text = text.replace("<jats:p>", " ").replace("</jats:p>", " ")
    return " ".join(text.split())
