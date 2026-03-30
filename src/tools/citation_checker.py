from __future__ import annotations

import re
from collections import Counter

from src.schemas.state import EvidenceSnippet
from src.utils.io import short_text


def suggest_citations_for_draft(draft: str, evidence: list[EvidenceSnippet], top_k: int = 3) -> str:
    report = build_citation_report(draft, evidence, top_k=top_k)
    return report or "- 暂无可用引用建议。"


def build_citation_report(draft: str, evidence: list[EvidenceSnippet], top_k: int = 3) -> str:
    if not draft.strip():
        return "- 暂无草稿，无法生成引用建议。"
    if not evidence:
        return "- 当前没有可用证据，建议先补充参考材料。"

    sentences = _split_sentences(draft)
    if not sentences:
        sentences = [draft.strip()]

    lines: list[str] = []
    explicit_citation_found = "[" in draft or "(" in draft
    for sentence in sentences[:6]:
        ranked = _rank_evidence(sentence, evidence)
        if not ranked:
            lines.append(f"- 待补证据：{short_text(sentence, 80)}")
            continue
        best = ranked[0]
        if best[1] <= 0:
            lines.append(f"- 证据较弱：{short_text(sentence, 80)}")
            lines.append("  建议：补充更贴近该论断的参考文献。")
            continue
        support_lines = []
        for item, score in ranked[:top_k]:
            support_lines.append(f"{item.title} [{item.source_id}] score={score:.3f}")
        lines.append(f"- 论断：{short_text(sentence, 80)}")
        lines.append(f"  建议引用：{'；'.join(support_lines)}")

    if not explicit_citation_found:
        lines.append("- 当前草稿几乎没有显式引用标记，建议在关键论断后增加引用。")
    return "\n".join(lines)


def _split_sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[。！？.!?])\s+", text.strip())
    return [item.strip() for item in parts if item.strip()]


def _rank_evidence(sentence: str, evidence: list[EvidenceSnippet]) -> list[tuple[EvidenceSnippet, float]]:
    sentence_counter = Counter(_tokenize(sentence))
    ranked: list[tuple[EvidenceSnippet, float]] = []
    for item in evidence:
        evidence_counter = Counter(_tokenize(f"{item.title} {item.snippet}"))
        overlap = sum(min(sentence_counter[token], evidence_counter[token]) for token in sentence_counter)
        score = overlap + item.score
        ranked.append((item, score))
    return sorted(ranked, key=lambda pair: pair[1], reverse=True)


def _tokenize(text: str) -> list[str]:
    return re.findall(r"\w+", text.lower())
