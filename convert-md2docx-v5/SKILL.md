---
name: convert-md2docx-v5
description: Production-grade Word document compiler (v5) featuring Ultra-HD 300 DPI Mermaid rendering, intelligent 3/4-page diagram overflow splitting into sequential panels with connector stubs, transparent diagram backgrounds, font anti-aliasing CSS, CommonMark path space escaping, and Executive Navy / Modern Guide theming. Supersedes convert-md2docx-v4.
---

# convert-md2docx-v5: Ultra-HD 300 DPI Document Compiler & Diagram Partitioning Engine

Use **convert-md2docx-v5** whenever you need to:
1. **Compile Markdown to DOCX with Native Ultra-HD 300 DPI Diagrams:**
   - **Ultra-HD Rasterization:** Defaults to scale factor 4 (`-s 4`) and automatically injects `dpi=(300, 300)` into PNG headers via Pillow for razor-sharp rendering in Word and Google Docs.
   - **Smart Transparent Backgrounds:** Diagrams default to `-b transparent`, preventing ugly white bounding blocks on dark themes or non-white pages.
   - **Font Anti-Aliasing CSS:** Bundles `diagram_style.css` enforcing Segoe UI/Roboto clean typography and subpixel font smoothing.
2. **3/4-Page Overflow Diagram Splitting with Connector Stubs:**
   - Detects tall flowcharts whose aspect ratio exceeds 3/4 printable page height (`height / width >= 1.04`).
   - Intelligently decomposes the chart across its top-level subgraphs into sequential figure panels (`Figure 1a`, `Figure 1b`).
   - Automatically injects **cross-subgraph connector stubs** (`◀ From: Subgraph` / `▶ Continue to: Subgraph`) to guarantee unbroken architectural comprehension across document page breaks.
3. **Robust CommonMark Path Escaping:**
   - Automatically wraps Windows file paths containing spaces into angle brackets (`![Alt](<path with spaces.png>)`) so `docx-cli` (remark-parse) never discards image assets.
4. **Zero-Disk-Waste Binary Sharing:**
   - Searches for `docx.exe` across v5, v4, v3, `docx-architect`, and system PATH without needing redundant 128MB binary duplicates.
5. **Precision Corporate & Academic Guide Styling:**
   - Shaded pastel code blocks (`#F0F4F9`), run-level inline code chips (`#E9EEF6`), unboxed indented callouts, borderless vertical tables, Executive Navy / Modern Guide themes, and ECMA-376 schema validation.

---

## Operating Workflows

### 1. Basic Compilation
```bash
python ~/.gemini/skills/convert-md2docx-v5/scripts/compile_docx.py document.md -o document.docx --title "Engineering Architecture Guide" --author "Author Name"
```

### 2. Corporate Presets & Executive Navy Theme
```bash
python ~/.gemini/skills/convert-md2docx-v5/scripts/compile_docx.py spec.md -o spec.docx --preset corporate --theme executive-navy
```

### 3. Diagram Exporting & Custom Sizing
```bash
python ~/.gemini/skills/convert-md2docx-v5/scripts/compile_docx.py architecture.md -o architecture.docx \
  --diagram-scale 4 \
  --diagram-dpi 300 \
  --diagram-bg transparent \
  --export-diagrams ./exported_diagrams
```

### 4. Disabling Diagram Splitting (if single-sheet poster format is desired)
```bash
python ~/.gemini/skills/convert-md2docx-v5/scripts/compile_docx.py spec.md -o spec.docx --no-split
```

---

## CLI Options Reference

| Flag | Default | Description |
|---|---|---|
| `-o, --output` | (Required) | Destination `.docx` file path |
| `--preset` | `none` | Front matter preset (`corporate`, `academic`, `none`) |
| `--theme` | `guide` | Palette theme (`guide`, `executive-navy`, `none`) |
| `--diagram-scale` | `4` | Mermaid raster scale multiplier (4 = Ultra-HD) |
| `--diagram-dpi` | `300` | Embedded PNG resolution metadata (DPI) |
| `--diagram-bg` | `transparent`| Diagram background color (`transparent`, `white`, `#hex`) |
| `--diagram-css` | Built-in | Path to custom CSS file for font anti-aliasing |
| `--no-split` | `False` | Disable automatic 3/4-page overflow diagram splitting |
| `--export-diagrams`| `None` | Directory to save rendered PNGs and MMD sources |
| `--skip-mermaid` | `False` | Skip rendering Mermaid diagrams |
| `--no-validate` | `False` | Skip ECMA-376 XML validation |
