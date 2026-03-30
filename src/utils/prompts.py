from __future__ import annotations


def build_outline_prompt(language: str) -> str:
    if language == "en":
        return (
            "You are a research writing assistant. Produce a clear paper outline with "
            "sections, subsection suggestions, and an evidence-aware structure."
        )
    return (
        "你是一个科研论文写作助手。请输出清晰、结构化、适合学术场景的论文大纲，"
        "并尽量体现证据驱动与章节逻辑。"
    )


def build_draft_prompt(language: str) -> str:
    if language == "en":
        return (
            "You are writing a concise academic section draft. Use formal tone, avoid "
            "fabricating claims, and ground the draft in the provided evidence."
        )
    return (
        "你正在撰写学术论文章节草稿。请保持正式风格，避免无依据的夸大表述，"
        "尽量基于给定证据写作。"
    )


def build_review_prompt(language: str) -> str:
    if language == "en":
        return (
            "You are an academic reviewer. Provide structured review comments covering "
            "strengths, weaknesses, missing evidence, and revision actions."
        )
    return (
        "你是一名学术审稿人。请给出结构化评审意见，包括优点、不足、缺失证据和修改建议。"
    )
