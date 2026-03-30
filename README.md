# pan-PaperCopilotAgent

`pan-PaperCopilotAgent` 是一个面向科研论文写作流程的多智能体助手。它接收用户的研究主题、参考文献、研究笔记或草稿，帮助完成文献整理、论文大纲生成、章节草稿辅助、章节重写、引用核查、在线学术检索与审稿式反馈，并可导出 `Markdown / LaTeX / BibTeX`。

这个项目按照 `hello-agents` `chapter16` 的“毕业设计”思路组织，重点不在“自动代写”，而在“把科研写作流程做成一个可分工、可追踪、可展示的 Agent 系统”。

## Project Goals

项目希望解决科研写作中最常见的四类问题：

- 材料分散：PDF、BibTeX、笔记和草稿通常分散在不同文件里
- 结构不稳：长文本写作容易中途跑偏，章节逻辑不一致
- 证据不足：生成内容流畅，但缺少能回溯到材料的证据支撑
- 修改成本高：用户知道“哪里不对”，但很难快速定位如何改

因此，这个项目强调四个核心能力：

- `Agent 分工`：不是单轮聊天，而是规划、检索、写作、评审分工协作
- `证据驱动`：写作时优先基于用户提供的材料给出证据片段
- `可改写`：不仅能生成，还能根据用户指令做学术化重写
- `可交付`：支持导出 `Markdown / LaTeX / BibTeX`，更接近真实论文工作流

## Features

- 文献材料解析：支持 `PDF`、`Markdown`、`TXT`、`BibTeX`
- 本地材料检索：对用户上传材料进行相似度检索，抽取证据片段
- 在线学术检索：可选接入 `Crossref`、`Semantic Scholar`、`arXiv`
- 大纲生成：根据主题、目标和材料生成论文结构建议
- 章节草稿：生成引言、相关工作、方法、实验、结论等章节初稿
- 章节重写：根据用户要求进行学术化润色、压缩、扩写或重点调整
- 引用核查：逐句给出支撑材料建议，提示证据薄弱位置
- 审稿反馈：从审稿人视角指出逻辑、表达和引用问题
- 多格式导出：将本次流程输出保存为 `Markdown / LaTeX / BibTeX`

## System Architecture

```text
User Input
  |
  v
Planner Agent
  | 规范化任务、确定重点章节、决定流程
  v
Retriever Agent
  |-- 本地材料解析: PDF / MD / TXT / BIB
  |-- 本地证据检索: TF-IDF / 关键词回退
  |-- 在线学术检索: Crossref / Semantic Scholar / arXiv
  v
Writer Agent
  |-- 生成论文大纲
  |-- 生成章节草稿
  |-- 根据改写要求输出重写稿
  v
Reviewer Agent
  |-- 引用核查
  |-- 审稿式反馈
  v
Exporter
  |-- Markdown
  |-- LaTeX
  |-- BibTeX
```

## Agent Design

- `Planner Agent`
  - 理解用户意图，规范化任务和章节目标
  - 决定当前更偏向 `outline / draft / review / rewrite / full`
- `Retriever Agent`
  - 读取本地材料并构建检索上下文
  - 在启用时执行在线学术搜索，补充候选论文
- `Writer Agent`
  - 生成大纲和章节草稿
  - 根据改写要求生成重写稿
  - 在没有 API Key 时回退到模板模式，保证演示稳定
- `Reviewer Agent`
  - 逐句给出引用建议
  - 从审稿视角输出优点、不足和下一步修改动作
- `Exporter`
  - 导出 Markdown 结果
  - 生成基础 LaTeX 文档骨架
  - 从材料中整理 BibTeX 文件

## Workflow

1. 用户输入研究主题、目标和材料
2. 系统解析 `PDF / MD / TXT / BIB`
3. 从本地材料中检索与主题最相关的证据片段
4. 可选执行在线学术检索，补充新论文候选
5. 生成论文大纲
6. 生成指定章节草稿
7. 根据改写要求输出重写稿
8. 对最终稿执行引用核查
9. 输出审稿反馈和修改建议
10. 导出 `Markdown / LaTeX / BibTeX`

## Demo Scenarios

推荐演示这五个场景：

1. 输入一个研究主题和两篇参考材料，生成论文大纲
2. 基于大纲生成“引言”草稿
3. 输入改写要求，把章节改成更像毕业论文的写法
4. 对重写稿执行逐句引用核查
5. 导出 `LaTeX` 和 `BibTeX`，展示它已接近真实交付格式

## Quick Start

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

复制 `.env.example` 为 `.env`，填入你的模型配置。

```env
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=replace_with_your_model
SEMANTIC_SCHOLAR_API_KEY=optional_api_key
```

说明：

- 如果未配置 `OPENAI_API_KEY`，项目仍可运行
- 没有 API Key 时，系统会使用内置模板模式产出可演示结果
- `SEMANTIC_SCHOLAR_API_KEY` 是可选项，没有时系统仍会尝试匿名访问

### 3. 运行 Web Demo

```bash
python app.py
```

### 4. 运行 Notebook Demo

打开 `main.ipynb`，按顺序执行即可。

## Demo Materials

为了保证仓库轻量，`examples/` 里只放了小体量的样例材料：

- `examples/sample_notes/research_notes.md`
- `examples/sample_notes/sample_refs.bib`
- `examples/sample_papers/paper_card_1.md`
- `examples/sample_papers/paper_card_2.md`

这些文件是精简示例，方便你演示工作流。后续你可以替换为真实论文 PDF、BibTeX 和研究笔记。

## Project Structure

```text
pan-PaperCopilotAgent/
├── README.md
├── requirements.txt
├── .env.example
├── main.ipynb
├── app.py
├── examples/
├── outputs/
└── src/
    ├── agents/
    │   ├── planner.py
    │   ├── retriever.py
    │   ├── writer.py
    │   └── reviewer.py
    ├── schemas/
    │   └── state.py
    ├── tools/
    │   ├── pdf_parser.py
    │   ├── bib_parser.py
    │   ├── retrieval.py
    │   ├── citation_checker.py
    │   ├── scholarly_search.py
    │   └── exporter.py
    ├── utils/
    │   ├── llm.py
    │   ├── io.py
    │   └── prompts.py
    └── workflows/
        └── writing_graph.py
```

## Key Modules

- `src/agents/planner.py`
  - 任务理解与写作计划
- `src/agents/retriever.py`
  - 材料加载与证据收集
- `src/agents/writer.py`
  - 大纲生成、章节草稿生成、章节重写
- `src/agents/reviewer.py`
  - 审稿式反馈与引用核查串联
- `src/tools/citation_checker.py`
  - 基于草稿句子和证据片段做启发式支持匹配
- `src/tools/scholarly_search.py`
  - 在线搜索 `Crossref`、`Semantic Scholar`、`arXiv`
- `src/tools/exporter.py`
  - 导出 Markdown、LaTeX 和 BibTeX
- `src/workflows/writing_graph.py`
  - 端到端工作流入口

## Evaluation Ideas

如果你要把它进一步包装成真正的毕业项目，建议增加一组固定评测任务：

- `任务完成率`
  - 是否成功生成大纲、草稿、重写稿、引用核查和审稿反馈
- `引用支撑率`
  - 草稿中的核心论断是否能匹配到候选证据
- `伪造引用率`
  - 是否产生无来源或错误来源的引用建议
- `改写有效性`
  - 重写稿是否满足用户提出的风格或结构要求
- `结构完整性`
  - 大纲是否包含摘要、引言、相关工作、方法、实验、结论
- `用户主观评分`
  - 可用性、清晰度、可修改性

## Why This Looks Like a Graduation Project

这个项目比普通聊天机器人更像“毕业设计”的原因在于：

- 有明确问题定义：论文写作流程辅助
- 有多角色协作：规划、检索、写作、评审
- 有真实工具链：材料解析、检索、在线搜索、改写、导出
- 有可复现流程：Notebook、Web UI、样例数据、输出文件
- 有评测空间：引用核查、伪造引用率、改写有效性都可以量化

## Limitations

- 当前版本更偏向“论文写作辅助”，不是自动投稿系统
- 引用建议基于启发式匹配，仍需要用户手动核验
- 对复杂 PDF 的表格、公式、双栏排版解析能力有限
- 在线学术检索依赖网络和第三方接口稳定性
- 当前导出的 LaTeX 是基础骨架，还不是完整排版模板
- 当前没有实现完整向量数据库和多轮版本管理

## Academic Integrity

本项目仅用于科研写作辅助，不鼓励将未经人工复核的内容直接用于正式投稿。用户需要自行检查：

- 事实准确性
- 引用对应关系
- 原创性与学术诚信

## Next Steps

后续建议继续增强：

- 接入真正的向量数据库
- 做更严格的 citation-grounding 校验
- 支持按章节重写、压缩、扩写和中英互译的批处理
- 增加版本管理和多轮修订历史
- 增加论文答辩 PPT 大纲与 rebuttal 辅助
