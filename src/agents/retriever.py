from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from src.schemas.state import EvidenceSnippet, SourceDocument
from src.tools.bib_parser import parse_bib_file
from src.tools.pdf_parser import parse_document_file
from src.tools.retrieval import SimpleRetriever


@dataclass
class RetrievalBundle:
    documents: list[SourceDocument]
    evidence: list[EvidenceSnippet]
    retriever: SimpleRetriever
    literature_table: str


class RetrieverAgent:
    """Load local materials and prepare a retrieval index."""

    def load_documents(self, material_paths: Iterable[str]) -> list[SourceDocument]:
        documents: list[SourceDocument] = []
        for raw_path in material_paths:
            path = Path(raw_path)
            if not path.exists():
                continue
            if path.suffix.lower() == ".bib":
                documents.extend(parse_bib_file(path))
            else:
                documents.append(parse_document_file(path))
        return documents

    def prepare(self, material_paths: Iterable[str], query: str, top_k: int = 5) -> RetrievalBundle:
        documents = self.load_documents(material_paths)
        retriever = SimpleRetriever(documents)
        evidence = retriever.query(query, top_k=top_k)
        literature_table = self.build_literature_table(documents)
        return RetrievalBundle(
            documents=documents,
            evidence=evidence,
            retriever=retriever,
            literature_table=literature_table,
        )

    @staticmethod
    def build_literature_table(documents: list[SourceDocument]) -> str:
        if not documents:
            return "当前没有可用材料。"

        lines = [
            "| ID | 标题 | 类型 | 路径 |",
            "| --- | --- | --- | --- |",
        ]
        for doc in documents:
            doc_type = doc.metadata.get("doc_type", "document")
            lines.append(
                f"| {doc.source_id} | {doc.title[:40]} | {doc_type} | {Path(doc.path).name} |"
            )
        return "\n".join(lines)
