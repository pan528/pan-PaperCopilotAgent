from __future__ import annotations

from src.schemas.state import EvidenceSnippet, ProjectRequest
from src.tools.citation_checker import build_citation_report
from src.utils.llm import LLMClient
from src.utils.prompts import build_review_prompt


class ReviewerAgent:
    """Provide reviewer-style feedback for the generated draft."""

    def __init__(self, llm: LLMClient | None = None) -> None:
        self.llm = llm or LLMClient()

    def review(
        self,
        request: ProjectRequest,
        draft: str,
        evidence: list[EvidenceSnippet],
        citation_report: str,
    ) -> str:
        fallback = (
            f"# 审稿反馈\n\n"
            f"1. 选题与问题定义\n"
            f"- 当前主题“{request.topic}”具备较强实践价值，但需要更明确地界定目标用户、使用场景和评测方式。\n\n"
            f"2. 结构优点\n"
            f"- 草稿已经突出 Agent 分工与证据驱动，这有利于与普通写作聊天机器人区分开来。\n"
            f"- 如果保留本地材料检索与在线学术检索双通路，系统的可扩展性会更强。\n\n"
            f"3. 主要不足\n"
            f"- 仍需要把“为什么需要多智能体”写得更具体。\n"
            f"- 需要明确引用哪些材料支撑了系统设计。\n"
            f"- 建议补一段关于局限性和学术诚信边界的说明。\n\n"
            f"4. 建议修改动作\n"
            f"- 增加一个场景化例子，说明用户如何从材料输入走到草稿输出。\n"
            f"- 在关键论断后补充引用。\n"
            f"- 在方法部分补充工作流图或状态流描述。\n\n"
            f"5. 引用核查\n"
            f"{citation_report}"
        )
        return self.llm.complete(
            system_prompt=build_review_prompt(request.language),
            user_prompt=(
                f"请从审稿人视角审查以下论文草稿，并给出结构化反馈。\n\n"
                f"主题：{request.topic}\n"
                f"章节：{request.section}\n"
                f"草稿：\n{draft}\n\n"
                f"引用核查：\n{citation_report}\n\n"
                f"要求：指出优点、不足、证据缺口和下一步修改动作。"
            ),
            fallback=fallback,
        )

    def build_citation_report(self, draft: str, evidence: list[EvidenceSnippet]) -> str:
        return build_citation_report(draft, evidence)
