from __future__ import annotations

import os
from pathlib import Path

import gradio as gr
from dotenv import load_dotenv

from src.workflows.writing_graph import run_pipeline


load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parent
DEFAULT_MATERIALS = [
    str(PROJECT_ROOT / "examples" / "sample_notes" / "research_notes.md"),
    str(PROJECT_ROOT / "examples" / "sample_notes" / "sample_refs.bib"),
    str(PROJECT_ROOT / "examples" / "sample_papers" / "paper_card_1.md"),
    str(PROJECT_ROOT / "examples" / "sample_papers" / "paper_card_2.md"),
]


def _resolve_uploads(files: list | None, use_examples: bool) -> list[str]:
    paths: list[str] = []
    for item in files or []:
        if hasattr(item, "name"):
            paths.append(item.name)
        else:
            paths.append(str(item))
    if use_examples or not paths:
        return DEFAULT_MATERIALS
    return paths


def run_demo(
    topic: str,
    goal: str,
    paper_type: str,
    language: str,
    section: str,
    task: str,
    discovery_query: str,
    enable_online_search: bool,
    rewrite_instruction: str,
    use_examples: bool,
    files: list | None,
):
    if not topic.strip():
        return "", "", "", "", "", "", "", "", "", "请先输入研究主题。"

    material_paths = _resolve_uploads(files, use_examples)
    result = run_pipeline(
        topic=topic,
        goal=goal,
        paper_type=paper_type,
        language=language,
        section=section,
        task=task,
        material_paths=material_paths,
        output_root=str(PROJECT_ROOT / "outputs"),
        discovery_query=discovery_query,
        enable_online_search=enable_online_search,
        rewrite_instruction=rewrite_instruction,
    )
    return (
        result["literature_table"],
        result["search_results"],
        result["outline"],
        result["draft"],
        result["rewritten_draft"],
        result["citation_report"],
        result["review"],
        result["export_path"],
        result["latex_path"],
        result["bib_path"],
    )


with gr.Blocks(title="pan-PaperCopilotAgent") as demo:
    gr.Markdown(
        """
        # pan-PaperCopilotAgent

        一个用于科研论文写作流程的多智能体助手。你可以上传论文材料，生成大纲、章节草稿、重写稿、引用核查和审稿式反馈，并导出 Markdown、LaTeX、BibTeX。
        """
    )

    with gr.Row():
        with gr.Column(scale=1):
            topic = gr.Textbox(label="研究主题", lines=2, value="面向科研写作的多智能体论文助手")
            goal = gr.Textbox(
                label="写作目标",
                lines=3,
                value="生成一篇毕业论文风格的中文初稿，重点突出系统设计、证据追踪和审稿反馈能力。",
            )
            paper_type = gr.Dropdown(
                label="论文类型",
                choices=["毕业论文", "课程论文", "会议论文", "项目报告"],
                value="毕业论文",
            )
            language = gr.Dropdown(label="输出语言", choices=["zh", "en"], value="zh")
            section = gr.Dropdown(
                label="重点章节",
                choices=["引言", "相关工作", "方法", "实验设计", "结论"],
                value="引言",
            )
            task = gr.Dropdown(
                label="执行模式",
                choices=["full", "outline", "draft", "review", "rewrite"],
                value="full",
            )
            discovery_query = gr.Textbox(
                label="在线检索查询",
                lines=2,
                value="scientific writing multi-agent retrieval",
            )
            enable_online_search = gr.Checkbox(label="启用在线学术检索", value=False)
            rewrite_instruction = gr.Textbox(
                label="改写要求",
                lines=3,
                value="把语言改得更正式，更像毕业论文写法，并强化问题定义与系统贡献。",
            )
            use_examples = gr.Checkbox(label="使用内置样例材料", value=True)
            files = gr.File(
                label="上传材料",
                file_count="multiple",
                file_types=[".pdf", ".md", ".txt", ".bib"],
            )
            run_button = gr.Button("运行工作流", variant="primary")

        with gr.Column(scale=2):
            literature_table = gr.Textbox(label="材料概览", lines=8)
            search_results = gr.Textbox(label="在线学术检索", lines=8)
            outline = gr.Textbox(label="论文大纲", lines=10)
            draft = gr.Textbox(label="初稿", lines=10)
            rewritten_draft = gr.Textbox(label="重写稿", lines=10)
            citation_report = gr.Textbox(label="引用核查", lines=10)
            review = gr.Textbox(label="审稿反馈", lines=10)
            markdown_path = gr.Textbox(label="Markdown 导出路径", lines=1)
            latex_path = gr.Textbox(label="LaTeX 导出路径", lines=1)
            bib_path = gr.Textbox(label="BibTeX 导出路径", lines=1)

    run_button.click(
        fn=run_demo,
        inputs=[
            topic,
            goal,
            paper_type,
            language,
            section,
            task,
            discovery_query,
            enable_online_search,
            rewrite_instruction,
            use_examples,
            files,
        ],
        outputs=[
            literature_table,
            search_results,
            outline,
            draft,
            rewritten_draft,
            citation_report,
            review,
            markdown_path,
            latex_path,
            bib_path,
        ],
    )


if __name__ == "__main__":
    server_name = os.getenv("GRADIO_SERVER_NAME", "127.0.0.1")
    server_port = int(os.getenv("GRADIO_SERVER_PORT", "7860"))
    demo.launch(server_name=server_name, server_port=server_port)
