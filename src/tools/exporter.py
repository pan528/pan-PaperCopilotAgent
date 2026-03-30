from __future__ import annotations

import re
from pathlib import Path

from src.schemas.state import SourceDocument, WorkflowState
from src.utils.io import write_markdown


SECTION_ORDER = [
    ("摘要", "abstract"),
    ("引言", "introduction"),
    ("相关工作", "related_work"),
    ("方法", "method"),
    ("实验设计", "experiments"),
    ("结论", "conclusion"),
]


def export_bundle(
    *,
    state: WorkflowState,
    documents: list[SourceDocument],
    output_dir: Path,
    base_name: str,
) -> tuple[str, str, str]:
    markdown_path = output_dir / f"{base_name}.md"
    latex_path = output_dir / f"{base_name}.tex"
    bib_path = output_dir / f"{base_name}.bib"

    markdown_text = _compose_markdown(state)
    bib_text = _compose_bibtex(documents)
    latex_text = _compose_latex(state, bibliography_name=bib_path.stem)

    markdown_resolved = write_markdown(markdown_path, markdown_text)
    latex_path.write_text(latex_text, encoding="utf-8")
    bib_path.write_text(bib_text, encoding="utf-8")
    return str(Path(markdown_resolved)), str(latex_path.resolve()), str(bib_path.resolve())


def _compose_markdown(state: WorkflowState) -> str:
    final_draft = state.rewritten_draft or state.draft or "本次未生成章节草稿。"
    return (
        f"# 写作结果\n\n"
        f"## 任务信息\n\n"
        f"- 主题：{state.request.topic}\n"
        f"- 目标：{state.request.goal}\n"
        f"- 论文类型：{state.request.paper_type}\n"
        f"- 输出语言：{state.request.language}\n"
        f"- 重点章节：{state.request.section}\n"
        f"- 执行模式：{state.request.task}\n"
        f"- 在线学术检索：{'开启' if state.request.enable_online_search else '关闭'}\n"
        f"- 检索查询：{state.request.discovery_query or state.request.topic}\n"
        f"- 改写要求：{state.request.rewrite_instruction or '无'}\n\n"
        f"## 材料概览\n\n"
        f"{state.literature_table}\n\n"
        f"## 在线学术检索\n\n"
        f"{state.search_results}\n\n"
        f"## 论文大纲\n\n"
        f"{state.outline or '本次未生成大纲。'}\n\n"
        f"## 初稿\n\n"
        f"{state.draft or '本次未生成初稿。'}\n\n"
        f"## 重写稿\n\n"
        f"{state.rewritten_draft or '本次未生成重写稿。'}\n\n"
        f"## 引用核查\n\n"
        f"{state.citation_report or '本次未生成引用核查。'}\n\n"
        f"## 审稿反馈\n\n"
        f"{state.review or '本次未生成审稿反馈。'}\n\n"
        f"## 最终版本\n\n"
        f"{final_draft}\n"
    )


def _compose_latex(state: WorkflowState, bibliography_name: str) -> str:
    final_draft = state.rewritten_draft or state.draft or ""
    sections = _sections_from_outline(state.outline, final_draft, state.request.section)
    lines = [
        "\\documentclass[12pt]{article}",
        "\\usepackage[UTF8]{ctex}",
        "\\usepackage[a4paper,margin=1in]{geometry}",
        "\\usepackage{hyperref}",
        "\\title{" + _escape_latex(state.request.topic) + "}",
        "\\author{pan-PaperCopilotAgent}",
        "\\date{\\today}",
        "\\begin{document}",
        "\\maketitle",
    ]
    if state.request.goal:
        lines.extend([
            "\\begin{abstract}",
            _escape_latex(state.request.goal),
            "\\end{abstract}",
        ])
    for title, content in sections:
        lines.append(f"\\section{{{_escape_latex(title)}}}")
        lines.append(_escape_latex(content or "待补充内容。"))
    lines.extend([
        "\\bibliographystyle{plain}",
        "\\bibliography{" + _escape_latex(bibliography_name) + "}",
        "\\end{document}",
    ])
    return "\n\n".join(lines)


def _compose_bibtex(documents: list[SourceDocument]) -> str:
    entries: list[str] = []
    used_keys: set[str] = set()
    for index, doc in enumerate(documents, start=1):
        raw_bibtex = doc.metadata.get("raw_bibtex", "").strip()
        if raw_bibtex:
            citation_key = doc.metadata.get("citation_key", f"ref_{index}")
            if citation_key in used_keys:
                continue
            used_keys.add(citation_key)
            entries.append(raw_bibtex)
            continue
        citation_key = _unique_key(doc.metadata.get("citation_key") or doc.source_id or f"ref_{index}", used_keys)
        title = doc.metadata.get("title", doc.title)
        authors = doc.metadata.get("authors", "Unknown")
        year = doc.metadata.get("year", "Unknown")
        howpublished = doc.path
        entry = (
            f"@misc{{{citation_key},\n"
            f"  title={{ {title} }},\n"
            f"  author={{ {authors} }},\n"
            f"  year={{ {year} }},\n"
            f"  howpublished={{ {howpublished} }}\n"
            f"}}"
        )
        entries.append(entry)
    if not entries:
        entries.append(
            "@misc{placeholder_ref,\n  title={ Placeholder Reference },\n  author={ Unknown },\n  year={ Unknown }\n}"
        )
    return "\n\n".join(entries) + "\n"


def _unique_key(raw_key: str, used_keys: set[str]) -> str:
    key = re.sub(r"[^a-zA-Z0-9_]+", "_", raw_key).strip("_") or "ref"
    if key not in used_keys:
        used_keys.add(key)
        return key
    index = 2
    while f"{key}_{index}" in used_keys:
        index += 1
    final_key = f"{key}_{index}"
    used_keys.add(final_key)
    return final_key


def _sections_from_outline(outline: str, final_draft: str, section_name: str) -> list[tuple[str, str]]:
    sections: list[tuple[str, str]] = []
    cleaned_outline = [line.strip() for line in outline.splitlines() if line.strip()]
    if cleaned_outline:
        for title, _key in SECTION_ORDER:
            if any(title in line for line in cleaned_outline):
                content = final_draft if title == section_name else "待根据后续流程补写。"
                sections.append((title, content))
    if not sections:
        sections.append((section_name, final_draft))
    return sections


def _escape_latex(text: str) -> str:
    replacements = {
        "\\": r"\\textbackslash{}",
        "&": r"\\&",
        "%": r"\\%",
        "$": r"\\$",
        "#": r"\\#",
        "_": r"\\_",
        "{": r"\\{",
        "}": r"\\}",
        "~": r"\\textasciitilde{}",
        "^": r"\\textasciicircum{}",
    }
    escaped = "".join(replacements.get(char, char) for char in text)
    return escaped.replace("\n", "\n\n")
