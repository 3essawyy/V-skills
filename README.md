# Universal Agent Skills for Gemini CLI

A curated, production-tested suite of **Quality-of-Life (QoL)** skills for [Gemini CLI](https://github.com/google/gemini-cli). These skills expand your CLI agent's capabilities across technical documentation styling, presentation ingestion, architectural stress-testing, and Git workflow automation.

---

## 🚀 Skills Catalog

| Skill | Category | Primary Focus & Capabilities | Trigger Phrases |
| :--- | :--- | :--- | :--- |
| **`doc-merc-v7`** | Documentation | Brief, deterministic merc-style Markdown: reader questions drive sections, fixed slot templates break complex ideas into simple points, hard word caps cut redundancy. Optional draw.io figures with LaTeX labels, on request. | *"format this"*, *"explain this system"*, *"document this"*, *"make a pretty doc"* |
| **`exam-review-notes-v2`** | Study & Learning | Exam review notes driven by past exams, under a length budget, with solved past papers and a mock. Optional draw.io figures with LaTeX labels, on request. | *"midterm review"*, *"final review"*, *"revision sheet"*, *"exam prep notes"* |
| **`doc-deep-dive`** | Documentation | Produces deeply structured, publication-quality technical guides and architectural specifications. | *"deep dive into"*, *"create a guide"*, *"document this topic"* |
| **`doc-deep-dive-code`** | Documentation | Bridges reference documentation with actual codebases, producing step-by-step code walkthroughs. | *"code walkthrough"*, *"deep dive with code"*, *"explain this codebase"* |
| **`doc-arch-drawio`** | Documentation | Builds clean draw.io architecture and workflow diagrams, with a render-and-inspect loop to fix layout issues. | *"architecture diagram"*, *"draw.io"*, *"beautify this diagram"* |
| **`convert-lecture-pdf2md-v4`** | Conversion | Converts lecture-slide PDFs into styled study Markdown, preserving figures, diagrams and equations, with coverage checks. | *"convert lecture pdf"*, *"slides to markdown"*, *"study notes from slides"* |
| **`convert-pptx2md-v2`** | Conversion | Converts `.pptx` presentations into Markdown with 2D spatial canvas reconstruction and shape-grid table synthesis. | *"convert pptx"*, *"powerpoint to md"*, *"parse presentation slides"* |
| **`wf-pr-creator`** | Engineering Workflow | End-to-end PR packager: audits commit history hygiene, decomposes git diffs, and synthesizes 4-section PR markdown. | *"create PR"*, *"package PR"*, *"draft PR description"*, *"PR workflow"* |
| **`wf-session-archive`** | Engineering Workflow | Synthesizes active CLI chat logs into durable Roman-numeral Master Findings and safely archives poison context. | *"archive sessions"*, *"wrap session"*, *"consolidate findings"*, *"session refactor"* |
| **`wf-grill-me-v4`** | Design & Architecture | Interrogates a design through codebase-grounded questions, writes a Before-vs-After plan, and waits for a green light before implementing. | *"grill me"*, *"poke holes"*, *"challenge this design"*, *"audit my plan"* |
| **`firecrawl-deep-research`** | Research | Produces cited analytical reports from open-web evidence. Needs Firecrawl. | *"deep research report on"* |
| **`firecrawl-research-papers`** | Research | Finds and synthesizes research papers and technical reports. Needs a Firecrawl API key. | *"literature review"*, *"survey of studies"* |
| **`find-skills`** | Utility | Helps discover and install agent skills. | *"is there a skill for"*, *"find a skill for X"* |

---

## 📦 Installation & Setup

Gemini CLI automatically discovers skills residing in your personal configuration directory:

### 1. Clone into your Gemini skills directory
```bash
# Windows (PowerShell)
cd $HOME\.gemini
git clone https://github.com/3essawyy/V-skills.git skills

# macOS / Linux
cd ~/.gemini
git clone https://github.com/3essawyy/V-skills.git skills
```

If you already have a `~/.gemini/skills` directory, you can initialize this repo directly inside it or clone into a subfolder.

### 2. Prerequisites
* **Python 3.10+** (required for `convert-*` and `wf-session-archive` helper scripts):
  ```bash
  pip install pymupdf python-pptx pillow
  ```

---

## 🛠️ Usage

Skills are activated dynamically by Gemini CLI based on your conversational intent and matching triggers. You can also explicitly request an agent to invoke a specific skill by name:

```text
> Activate doc-merc-v7 and format this API guide.
> Use wf-pr-creator to prepare a Pull Request description for my active branch.
> Grill me on this microservices migration plan.
```

---

## 🛡️ License

Distributed under the [MIT License](LICENSE).
