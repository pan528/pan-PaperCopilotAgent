from __future__ import annotations

from dataclasses import dataclass

from src.schemas.state import ProjectRequest


@dataclass
class PlanResult:
    task: str
    section: str
    notes: list[str]


class PlannerAgent:
    """Normalize the user's request into a small execution plan."""

    VALID_TASKS = {"full", "outline", "draft", "review", "rewrite"}

    def plan(self, request: ProjectRequest) -> PlanResult:
        task = request.task if request.task in self.VALID_TASKS else "full"
        section = request.section.strip() or "引言"
        notes = [
            f"论文类型：{request.paper_type}",
            f"输出语言：{request.language}",
            f"当前重点章节：{section}",
        ]
        if request.enable_online_search:
            notes.append(f"在线学术检索已开启，查询词：{request.discovery_query or request.topic}")
        if request.rewrite_instruction.strip():
            notes.append(f"本次包含改写要求：{request.rewrite_instruction}")

        if task == "outline":
            notes.append("本次流程侧重结构设计，不展开完整章节写作。")
        elif task == "draft":
            notes.append("本次流程将先生成大纲，再重点生成一个章节草稿。")
        elif task == "review":
            notes.append("本次流程会生成草稿并优先输出审稿式反馈。")
        elif task == "rewrite":
            notes.append("本次流程会先生成初稿，再根据改写要求输出重写版本。")
        else:
            notes.append("本次流程将执行完整链路：整理材料、生成大纲、草稿、改写和评审反馈。")
        return PlanResult(task=task, section=section, notes=notes)
