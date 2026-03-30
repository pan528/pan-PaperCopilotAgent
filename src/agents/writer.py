from __future__ import annotations

from src.schemas.state import EvidenceSnippet, ProjectRequest, SourceDocument
from src.utils.llm import LLMClient
from src.utils.prompts import build_draft_prompt, build_outline_prompt


class WriterAgent:
    """Generate outline and section drafts from retrieved evidence."""

    def __init__(self, llm: LLMClient | None = None) -> None:
        self.llm = llm or LLMClient()

    def generate_outline(
        self,
        request: ProjectRequest,
        documents: list[SourceDocument],
        evidence: list[EvidenceSnippet],
        search_context: str = "",
    ) -> str:
        source_titles = "\n".join(f"- {doc.title}" for doc in documents[:6]) or "- 当前暂无材料"
        evidence_block = self._format_evidence(evidence)
        online_context = search_context if search_context.strip() else "当前未提供在线检索补充结果。"
        fallback = (
            f"# 论文大纲建议\n\n"
            f"研究主题：{request.topic}\n"
            f"写作目标：{request.goal or '形成一份结构清晰的论文初稿'}\n\n"
            f"1. 摘要\n"
            f"2. 引言\n"
            f"   - 研究背景与问题定义\n"
            f"   - 当前方法的主要不足\n"
            f"   - 本文拟解决的问题与贡献\n"
            f"3. 相关工作\n"
            f"   - 学术写作助手\n"
            f"   - 检索增强生成\n"
            f"   - 多智能体协作写作\n"
            f"4. 系统方法\n"
            f"   - 系统架构\n"
            f"   - Agent 分工\n"
            f"   - 证据追踪与引用建议\n"
            f"5. 实验与案例分析\n"
            f"   - 演示场景设计\n"
            f"   - 输出质量分析\n"
            f"6. 局限性与未来工作\n"
            f"7. 结论\n\n"
            f"可优先参考的材料：\n{source_titles}\n\n"
            f"当前检索到的核心证据：\n{evidence_block}\n\n"
            f"在线检索补充：\n{online_context}"
        )
        return self.llm.complete(
            system_prompt=build_outline_prompt(request.language),
            user_prompt=(
                f"请为以下主题生成论文大纲。\n\n"
                f"主题：{request.topic}\n"
                f"目标：{request.goal}\n"
                f"论文类型：{request.paper_type}\n"
                f"核心材料：\n{source_titles}\n\n"
                f"证据片段：\n{evidence_block}\n\n"
                f"在线检索补充：\n{online_context}"
            ),
            fallback=fallback,
        )

    def draft_section(
        self,
        request: ProjectRequest,
        outline: str,
        evidence: list[EvidenceSnippet],
        search_context: str = "",
    ) -> str:
        evidence_block = self._format_evidence(evidence)
        online_context = search_context if search_context.strip() else "当前未提供在线检索补充结果。"
        citations = "；".join(f"{item.title} [{item.source_id}]" for item in evidence[:3]) or "暂无明确引用"
        fallback = (
            f"## {request.section}\n\n"
            f"围绕“{request.topic}”这一主题，当前学术写作流程面临两个常见问题：其一，用户往往难以在大量材料中快速建立结构化认知；其二，写作产出与引用证据之间缺少稳定映射，导致草稿虽然流畅，但可追溯性不足。"
            f"基于现有材料，我们可以将问题重新表述为：如何构建一个兼具规划能力、检索能力与评审能力的论文写作助手，用于支持毕业论文这类较长链路任务。\n\n"
            f"从现有材料和在线检索结果来看，检索增强与多智能体协作是两个重要方向。前者强调在生成前先找证据，减少无依据的扩写；后者强调将规划、写作和评审分工，从而提升长文本任务的可控性。"
            f"因此，本文将系统设计为由 Planner、Retriever、Writer 和 Reviewer 四类角色协同完成写作任务，并在输出阶段补充引用建议和审稿反馈，以增强论文草稿的可信度与可修改性。\n\n"
            f"本节可优先引用的材料包括：{citations}。\n\n"
            f"证据摘录：\n{evidence_block}\n\n"
            f"在线检索补充：\n{online_context}"
        )
        return self.llm.complete(
            system_prompt=build_draft_prompt(request.language),
            user_prompt=(
                f"请根据下面的信息为论文撰写“{request.section}”章节草稿。\n\n"
                f"主题：{request.topic}\n"
                f"写作目标：{request.goal}\n"
                f"论文大纲：\n{outline}\n\n"
                f"证据片段：\n{evidence_block}\n\n"
                f"在线检索补充：\n{online_context}\n\n"
                f"要求：尽量学术化表达，适度引用材料标题。"
            ),
            fallback=fallback,
        )

    def rewrite_section(
        self,
        request: ProjectRequest,
        draft: str,
        evidence: list[EvidenceSnippet],
        rewrite_instruction: str,
        search_context: str = "",
    ) -> str:
        if not rewrite_instruction.strip():
            return draft
        evidence_block = self._format_evidence(evidence)
        online_context = search_context if search_context.strip() else "当前未提供在线检索补充结果。"
        fallback = (
            f"## {request.section}（重写稿）\n\n"
            f"改写要求：{rewrite_instruction}\n\n"
            f"{draft}\n\n"
            f"说明：本次重写优先保留原有论证框架，同时根据改写要求调整表达风格、结构层次或论证重点。\n\n"
            f"可参考证据：\n{evidence_block}\n\n"
            f"在线检索补充：\n{online_context}"
        )
        return self.llm.complete(
            system_prompt=build_draft_prompt(request.language),
            user_prompt=(
                f"请根据以下改写要求重写这段论文章节草稿。\n\n"
                f"章节：{request.section}\n"
                f"改写要求：{rewrite_instruction}\n\n"
                f"原始草稿：\n{draft}\n\n"
                f"证据片段：\n{evidence_block}\n\n"
                f"在线检索补充：\n{online_context}\n\n"
                f"要求：保留核心观点，但让改写目标更明显。"
            ),
            fallback=fallback,
        )

    @staticmethod
    def _format_evidence(evidence: list[EvidenceSnippet]) -> str:
        if not evidence:
            return "- 暂无检索证据"
        lines = []
        for item in evidence:
            lines.append(
                f"- [{item.source_id}] {item.title} | score={item.score:.3f}\n"
                f"  {item.snippet}"
            )
        return "\n".join(lines)
