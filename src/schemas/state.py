from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class SourceDocument:
    source_id: str
    title: str
    content: str
    path: str
    metadata: dict[str, str] = field(default_factory=dict)


@dataclass
class EvidenceSnippet:
    source_id: str
    title: str
    snippet: str
    score: float
    path: str


@dataclass
class SearchHit:
    title: str
    source: str
    url: str
    year: str = "Unknown"
    authors: str = "Unknown"
    abstract: str = ""


@dataclass
class ProjectRequest:
    topic: str
    goal: str = ""
    paper_type: str = "毕业论文"
    language: str = "zh"
    section: str = "引言"
    task: str = "full"
    material_paths: list[str] = field(default_factory=list)
    discovery_query: str = ""
    enable_online_search: bool = False
    rewrite_instruction: str = ""


@dataclass
class WorkflowState:
    request: ProjectRequest
    literature_table: str = ""
    search_results: str = ""
    outline: str = ""
    draft: str = ""
    rewritten_draft: str = ""
    citation_report: str = ""
    review: str = ""
    export_path: str = ""
    latex_path: str = ""
    bib_path: str = ""
