# Universal Agent Skills for Claude Code

A curated, production-tested suite of **Quality-of-Life (QoL)** skills for [Claude Code](https://code.claude.com/docs/en/skills). These skills expand your agent's capabilities across technical documentation styling, presentation ingestion, architectural stress-testing, and Git workflow automation.

---

## 🚀 Skills Catalog

| Skill | Category | Primary Focus & Capabilities | Trigger Phrases |
| :--- | :--- | :--- | :--- |
| **`doc-merc-v7`** | Documentation | Brief, deterministic merc-style Markdown: reader questions drive sections, fixed slot templates break complex ideas into simple points, hard word caps cut redundancy. Optional draw.io figures with LaTeX labels, on request. | *"format this"*, *"explain this system"*, *"document this"*, *"make a pretty doc"* |
| **`exam-review-notes-v2`** | Study & Learning | Exam review notes driven by past exams, under a length budget, with solved past papers and a mock. Optional draw.io figures with LaTeX labels, on request. | *"midterm review"*, *"final review"*, *"revision sheet"*, *"exam prep notes"* |
| **`doc-deep-dive`** | Documentation | Produces deeply structured, publication-quality technical guides and architectural specifications. | *"deep dive into"*, *"create a guide"*, *"document this topic"* |
| **`doc-deep-dive-code`** | Documentation | Bridges reference documentation with actual codebases, producing step-by-step code walkthroughs. | *"code walkthrough"*, *"deep dive with code"*, *"explain this codebase"* |
| **`doc-arch-drawio-v2`** | Documentation | Builds clean draw.io architecture and workflow diagrams, with a render-and-inspect loop to fix layout issues. | *"architecture diagram"*, *"draw.io"*, *"beautify this diagram"* |
| **`convert-md2docx-v5`** | Conversion | Compiles Markdown to DOCX with native Ultra-HD 300 DPI diagrams, automatic overflow diagram splitting, and Executive Navy styling. | *"markdown to docx"*, *"compile docx"*, *"convert md to word"* |
| **`convert-lecture-pdf2md-v4`** | Conversion | Converts lecture-slide PDFs into styled study Markdown, preserving figures, diagrams and equations, with coverage checks. | *"convert lecture pdf"*, *"slides to markdown"*, *"study notes from slides"* |
| **`convert-pptx2md-v2`** | Conversion | Converts `.pptx` presentations into Markdown with 2D spatial canvas reconstruction and shape-grid table synthesis. | *"convert pptx"*, *"powerpoint to md"*, *"parse presentation slides"* |
| **`wf-pr-creator-v2`** | Engineering Workflow | End-to-end PR packager with chronological thread-comment revision updates, commit hygiene audits, and automated dispatch. | *"create PR"*, *"package PR"*, *"draft PR description"*, *"revision comments"* |
| **`wf-session-archive`** | Engineering Workflow | Synthesizes active CLI chat logs into durable Roman-numeral Master Findings and safely archives poison context. | *"archive sessions"*, *"wrap session"*, *"consolidate findings"*, *"session refactor"* |
| **`wf-grill-me-v4`** | Design & Architecture | Interrogates a design through codebase-grounded questions, writes a Before-vs-After plan, and waits for a green light before implementing. | *"grill me"*, *"poke holes"*, *"challenge this design"*, *"audit my plan"* |
| **`graphify`** | Architecture & Knowledge | Turns codebases, documentation, or media into persistent knowledge graphs with god nodes and GraphRAG JSON. | *"graphify"*, *"codebase knowledge graph"* |
| **`firecrawl-deep-research`** | Research | Produces cited analytical reports from open-web evidence. Needs Firecrawl. | *"deep research report on"* |
| **`firecrawl-research-papers`** | Research | Finds and synthesizes research papers and technical reports. Needs a Firecrawl API key. | *"literature review"*, *"survey of studies"* |
| **`find-skills`** | Utility | Helps discover and install agent skills. | *"is there a skill for"*, *"find a skill for X"* |

---

## 📦 Installation & Setup

Claude Code automatically discovers skills in your personal skills directory (`~/.claude/skills/<skill-name>/SKILL.md`).

### 1. Clone into your Claude Code skills directory
```bash
# Windows (PowerShell)
git clone https://github.com/3essawyy/V-skills.git $HOME\.claude\skills

# macOS / Linux
git clone https://github.com/3essawyy/V-skills.git ~/.claude/skills
```

If `~/.claude/skills` already has content, `git clone` will refuse to use it. Clone elsewhere and copy the skill folders you want into it.

### 2. Prerequisites
* **Python 3.10+** (required for `convert-*` and `wf-session-archive` helper scripts):
  ```bash
  pip install pymupdf python-pptx pillow
  ```

---

## 🛠️ Usage

Claude Code loads a skill when your request matches its description. You can also invoke one by name, as `/<skill-name>` or in plain words:

```text
> /doc-merc-v7 format this API guide.
> Use wf-pr-creator to prepare a Pull Request description for my active branch.
> Grill me on this microservices migration plan.
```

---

## 🛡️ License

Distributed under the [MIT License](LICENSE).
