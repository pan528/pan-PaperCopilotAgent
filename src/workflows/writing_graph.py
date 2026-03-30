from __future__ import annotations

from datetime import datetime
from pathlib import Path

from src.agents.planner import PlannerAgent
from src.agents.retriever import RetrieverAgent
from src.agents.reviewer import ReviewerAgent
from src.agents.writer import WriterAgent
from src.schemas.state import ProjectRequest, WorkflowState
from src.tools.exporter import export_bundle
from src.tools.scholarly_search import format_search_results, search_scholarly_sources
from src.utils.io import ensure_dir, slugify


def run_pipeline(
    topic: str,
    goal: str = "",
    paper_type: str = "毕业论文",
    language: str = "zh",
    section: str = "引言",
    task: str = "full",
    material_paths: list[str] | None = None,
    output_root: str = "outputs",
    discovery_query: str = "",
    enable_online_search: bool = False,
    rewrite_instruction: str = "",
) -> dict[str, str]:
    request = ProjectRequest(
        topic=topic,
        goal=goal,
        paper_type=paper_type,
        language=language,
        section=section,
        task=task,
        material_paths=material_paths or [],
        discovery_query=discovery_query,
        enable_online_search=enable_online_search,
        rewrite_instruction=rewrite_instruction,
    )

    planner = PlannerAgent()
    plan = planner.plan(request)

    retriever_agent = RetrieverAgent()
    retrieval_bundle = retriever_agent.prepare(
        material_paths=request.material_paths,
        query=" ".join([request.topic, request.goal, plan.section, request.discovery_query, request.rewrite_instruction]),
        top_k=5,
    )

    writer_agent = WriterAgent()
    reviewer_agent = ReviewerAgent()
    state = WorkflowState(request=request, literature_table=retrieval_bundle.literature_table)

    search_query = request.discovery_query.strip() or request.topic
    if request.enable_online_search:
        search_results = search_scholarly_sources(search_query, limit=3)
        state.search_results = format_search_results(search_results)
    else:
        state.search_results = "当前未执行在线学术检索。"

    if plan.task in {"outline", "draft", "review", "rewrite", "full"}:
        state.outline = writer_agent.generate_outline(
            request=request,
            documents=retrieval_bundle.documents,
            evidence=retrieval_bundle.evidence,
            search_context=state.search_results,
        )

    if plan.task in {"draft", "review", "rewrite", "full"}:
        state.draft = writer_agent.draft_section(
            request=request,
            outline=state.outline,
            evidence=retrieval_bundle.evidence,
            search_context=state.search_results,
        )

    should_rewrite = bool(state.draft) and (plan.task in {"rewrite", "full"} or request.rewrite_instruction.strip())
    if should_rewrite:
        state.rewritten_draft = writer_agent.rewrite_section(
            request=request,
            draft=state.draft,
            evidence=retrieval_bundle.evidence,
            rewrite_instruction=request.rewrite_instruction,
            search_context=state.search_results,
        )

    final_draft = state.rewritten_draft or state.draft

    if final_draft and plan.task in {"draft", "review", "rewrite", "full"}:
        state.citation_report = reviewer_agent.build_citation_report(
            draft=final_draft,
            evidence=retrieval_bundle.evidence,
        )

    if final_draft and plan.task in {"review", "rewrite", "full"}:
        state.review = reviewer_agent.review(
            request=request,
            draft=final_draft,
            evidence=retrieval_bundle.evidence,
            citation_report=state.citation_report,
        )

    state.export_path, state.latex_path, state.bib_path = _export_state(
        state=state,
        documents=retrieval_bundle.documents,
        output_root=output_root,
    )
    return {
        "literature_table": state.literature_table,
        "search_results": state.search_results,
        "outline": state.outline,
        "draft": state.draft,
        "rewritten_draft": state.rewritten_draft,
        "citation_report": state.citation_report,
        "review": state.review,
        "export_path": state.export_path,
        "latex_path": state.latex_path,
        "bib_path": state.bib_path,
    }


def _export_state(state: WorkflowState, documents: list, output_root: str) -> tuple[str, str, str]:
    output_dir = ensure_dir(output_root)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    base_name = f"{slugify(state.request.topic)}_{timestamp}"
    return export_bundle(
        state=state,
        documents=documents,
        output_dir=Path(output_dir),
        base_name=base_name,
    )
