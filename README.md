# Universal Agent Skills for Gemini CLI & Claude Code

A curated, production-tested suite of **Quality-of-Life (QoL)** skills for both [Gemini CLI](https://github.com/google/gemini-cli) and [Claude Code](https://code.claude.com/docs/en/skills). These skills expand your CLI agent's capabilities across technical documentation styling, presentation ingestion, architectural stress-testing, browser automation, and Git workflow automation.

---

## 🚀 Skills Catalog

| Skill | Category | Primary Focus & Capabilities | Trigger Phrases |
| :--- | :--- | :--- | :--- |
| **`doc-merc-v7`** | Documentation | Brief, deterministic merc-style Markdown: reader questions drive sections, fixed slot templates break complex ideas into simple points, hard word caps cut redundancy. Optional draw.io figures with LaTeX labels. | *"format this"*, *"explain this system"*, *"document this"*, *"make a pretty doc"* |
| **`exam-review-notes-v2`** | Study & Learning | Exam review notes driven by past exams, under a length budget, with solved past papers and a mock. Optional draw.io figures with LaTeX labels. | *"midterm review"*, *"final review"*, *"revision sheet"*, *"exam prep notes"* |
| **`atomizer`** | Study & Learning | Human-in-the-loop teaching in baby steps: one idea, one check question, no moving on until it lands. Works on code, lectures, problems and GUI tools. | *"/atomizer"*, *"atomize this"*, *"baby steps"* |
| **`doc-deep-dive`** | Documentation | Produces deeply structured, publication-quality technical guides and architectural specifications. | *"deep dive into"*, *"create a guide"*, *"document this topic"* |
| **`doc-deep-dive-code`** | Documentation | Bridges reference documentation with actual codebases, producing step-by-step code walkthroughs. | *"code walkthrough"*, *"deep dive with code"*, *"explain this codebase"* |
| **`doc-arch-drawio-v2`** | Documentation | Builds clean Draw.io architecture and workflow diagrams with closed-loop visual validation and Executive Navy styling. | *"architecture diagram"*, *"draw.io"*, *"beautify this diagram"* |
| **`convert-md2docx-v5`** | Conversion | Compiles Markdown to DOCX with native Ultra-HD 300 DPI diagrams, automatic overflow diagram splitting, and Executive Navy styling. | *"markdown to docx"*, *"compile docx"*, *"convert md to word"* |
| **`convert-lecture-pdf2md-v4`** | Conversion | Converts lecture-slide PDFs into styled study Markdown, preserving figures, diagrams and equations, with coverage checks. | *"convert lecture pdf"*, *"slides to markdown"*, *"study notes from slides"* |
| **`convert-pptx2md-v2`** | Conversion | Converts `.pptx` presentations into Markdown with 2D spatial canvas reconstruction and shape-grid table synthesis. | *"convert pptx"*, *"powerpoint to md"*, *"parse presentation slides"* |
| **`agent-browser`** | Browser Automation | Fast native Chrome/Chromium CLI via CDP for AI agents: element refs, accessibility snapshots, web app QA, form fills. | *"open website"*, *"test this web app"*, *"automate browser"*, *"take screenshot"* |
| **`wf-pr-creator-v2`** | Engineering Workflow | End-to-end PR packager with chronological thread-comment revision updates, commit hygiene audits, and automated dispatch. | *"create PR"*, *"package PR"*, *"draft PR description"*, *"revision comments"* |
| **`wf-session-archive`** | Engineering Workflow | Synthesizes active CLI chat logs into durable Roman-numeral Master Findings and safely archives poison context. | *"archive sessions"*, *"wrap session"*, *"consolidate findings"*, *"session refactor"* |
| **`wf-grill-me-v4`** | Design & Architecture | Interrogates a design through codebase-grounded questions, writes a Before-vs-After plan adapting to `.gemini/` or `.claude/`, and gates execution. | *"grill me"*, *"poke holes"*, *"challenge this design"*, *"audit my plan"* |
| **`graphify`** | Architecture & Knowledge | Turns codebases, documentation, or media into persistent knowledge graphs with god nodes and GraphRAG JSON. | *"graphify"*, *"codebase knowledge graph"* |
| **`firecrawl-deep-research`** | Research | Produces cited analytical reports from open-web evidence. Needs Firecrawl. | *"deep research report on"* |
| **`firecrawl-research-papers`** | Research | Finds and synthesizes research papers and technical reports. Needs a Firecrawl API key. | *"literature review"*, *"survey of studies"* |
| **`find-skills`** | Utility | Helps discover and install agent skills. | *"is there a skill for"*, *"find a skill for X"* |

---

## 📦 Installation & Setup

Both Gemini CLI and Claude Code automatically discover skills in their respective personal skills directory:

### 1. Clone into your skills directory

#### For Gemini CLI:
```bash
# Windows (PowerShell)
git clone https://github.com/3essawyy/V-skills.git $HOME\.gemini\skills

# macOS / Linux
git clone https://github.com/3essawyy/V-skills.git ~/.gemini/skills
```

#### For Claude Code:
```bash
# Windows (PowerShell)
git clone https://github.com/3essawyy/V-skills.git $HOME\.claude\skills

# macOS / Linux
git clone https://github.com/3essawyy/V-skills.git ~/.claude/skills
```

*Note: If your skills directory already contains existing files, clone into a separate temporary directory and copy the desired skill subfolders.*

### 2. Prerequisites
* **Python 3.10+** (required for `convert-*`, `doc-arch-drawio`, and `wf-session-archive` helper scripts):
  ```bash
  pip install pymupdf python-pptx pillow
  ```
* **Node.js** (optional, for `agent-browser`):
  ```bash
  npm i -g agent-browser && agent-browser install
  ```

---

## 🛠️ Usage

Your agent activates a skill whenever your prompt matches its description. You can also invoke skills directly:

```text
> /doc-merc-v7 format this API guide.
> Use wf-pr-creator to prepare a Pull Request description for my active branch.
> Grill me on this microservices migration plan.
```

---

## 🛡️ License

Distributed under the [MIT License](LICENSE).
