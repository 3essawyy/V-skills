---
name: doc-arch-drawio
description: Specialized architectural diagram engineer for Draw.io (diagrams.net). Generates clean, aesthetic, anti-soup enterprise architecture diagrams using Valeo Executive Navy styling, telegraphic labels, explicit waypoint routing, and an autonomous closed-loop visual inspection engine (XML -> PNG -> Vision Audit -> Reiterate). Use when creating, revamping, beautifying, or structuring system architectures, pipelines, or workflow diagrams in .drawio format.
---

# Architectural Diagram Engineering Skill (`doc-arch-drawio`)
### Enterprise Systems Architecture Visualization & Anti-Soup Diagramming Engine

`doc-arch-drawio` transforms complex, multi-agent pipelines and enterprise software systems into clean, readable, professional **Draw.io (`.drawio`)** diagrams. It enforces strict **Anti-Soup Architecture Laws**, eliminating walls of bulleted prose in favor of clear component boundaries, crisp visual hierarchy, explicit waypoint routing, and closed-loop visual self-validation.

---

## 1. Core Anti-Soup Architecture Laws

Traditional diagram generators cram paragraphs, lists of bullet points, and code excerpts into 80px boxes, turning architectural diagrams into an unreadable "soup of words". `doc-arch-drawio` mandates five foundational rules:

### Law 1: Component Cards, Not Prose Walls
* Nodes represent **actors, services, stages, decisions, and artifacts**—never instruction manuals.
* Detailed requirements belong in accompanying Markdown documents (`HLD.md`, `User_Manual.md`), never inside diagram boxes.

### Law 2: The "1 + 1 + 1" Telegraphic Labeling Cap
Every component card is strictly capped at three lines of text:
1. **Title (Bold):** Component or Stage name (e.g. `Stage S0: Dynamic Intake`, `Gen-1: Functional Producer`).
2. **Subtitle (Regular):** Single-line telegraphic role or action (e.g. `5-Gate Parameter Extraction`, `Core Happy Paths & E2E Traversal`).
3. **Artifact / Command (Italic/Code):** Single-line input, output, or execution flag (e.g. `writes: draft_test_cases.csv`, `flag: --role=functional`).
* **Zero Bullet Lists:** Bullet points (`•`) inside component cards are strictly forbidden unless displaying exactly two 3-word metric thresholds.

### Law 3: Structured Functional Lanes & Containers
* Group related stages into **Containers / Swimlanes** with subtle contrasting backgrounds.
* Flow moves strictly in a single dominant direction: **Left-to-Right** (pipeline/sequence) or **Top-to-Bottom** (hierarchy/layers).
* Dedicated bottom rail for cross-cutting infrastructure (SCM, CI/CD, Observability).

### Law 4: High-Contrast Orthogonal Routing & Gutter Channels
* All connections MUST use orthogonal routing (`edgeStyle=orthogonalEdgeStyle;rounded=1;`).
* **Gutter Channels & Explicit Waypoints:** Mandate at least 40px gutters between columns and cards. Connectors linking non-adjacent cards or returning via feedback/remediation loops MUST NOT rely on auto-routing (which cuts through intermediate boxes). Instead, declare explicit waypoints routing through external gutters:
  ```xml
  <mxCell id="edge_remediation" edge="1" parent="1" source="deadlock" target="producer_council"
          style="edgeStyle=orthogonalEdgeStyle;rounded=1;strokeColor=#F59E0B;strokeWidth=2;dashed=1;">
    <mxGeometry relative="1" as="geometry">
      <Array as="points">
        <mxPoint x="1440" y="540" />
        <mxPoint x="730" y="540" />
      </Array>
    </mxGeometry>
  </mxCell>
  ```
* **Distinct Port Anchors:** Avoid placing multiple arrows at the identical port coordinate (`(0.5, 1)`). Stagger entry/exit points (e.g. `exitX=0.25`, `exitX=0.75`) or route them along separated parallel tracks to guarantee zero overlapping lines.
* Color-code connectors by semantics:
  - *Data / Artifact Flow:* Cyan (`#38BDF8`)
  - *Success / Promotion:* Emerald (`#10B981`)
  - *Remediation / Rejection Loop:* Amber (`#F59E0B`)
  - *Deadlock / Escalation:* Coral/Red (`#EF4444`)

---

## 2. Diagram Color Palettes

### Primary: Clean Enterprise Light Palette (Eye-Friendly & Default)
Optimized for day-to-day documentation, Word/PDF exports, and reduced eye strain:
```text
Canvas Background:       #F8FAFC  (Soft Slate-50, zero glare)
Lane / Container Fill:   #F1F5F9  (Slate-100 Container)
Lane Stroke:             #CBD5E1  (Clean Slate-300 Border)
Lane Header Font:        #0369A1  (Ocean Blue)
Card Fill (Default):     #FFFFFF  (Pure White Card)
Card Stroke:             #0284C7  (Accent Blue Border, 1.5px)
Card Title Font:         #0F172A  (Deep Slate Bold)
Card Subtitle Font:      #475569  (Legible Slate-600)
Artifact / Tag Font:     #0369A1  (Ocean Blue Italic)
Header Fill:             #FFFFFF  (Pure White Header Banner)
Header Stroke / Accent:  #0284C7  (Accent Blue Border)
Header Title Font:       #0F172A  (Deep Slate Bold)
Header Subtitle Font:    #475569  (Slate-600)
Data Connector:          #0284C7  (Accent Blue Arrow, 2px)
Edge Label Fill / Text:  #FFFFFF  (White chip) / #1E293B (Deep Slate)
Success / Promotion:     #059669  (Emerald Green) / Fill: #F0FDF4
Remediation / External:  #D97706  (Warm Amber) / Fill: #FFFBEB
Alert / Deadlock:        #DC2626  (Coral Red) / Fill: #FEF2F2
```

### Alternate: Valeo Executive Navy & Merc Palette (Dark Mode)
For high-contrast dark presentations:
```text
Canvas Background:       #0B1329  (Deep Space Navy)
Lane / Container Fill:   #0E1A30  (Midnight Slate)
Lane Stroke:             #1E293B  (Subtle Border)
Card Fill (Default):     #162847  (Navy Card)
Card Stroke:             #0284C7  (Accent Blue)
Header Fill / Stroke:    #0B1329  / #38BDF8 (Vibrant Cyan)
Success / Promotion:     #10B981  (Emerald Green)
Remediation / Alert:     #F59E0B  (Amber) / #EF4444 (Coral)
Primary Font Color:      #F8FAFC  (Slate White)
Muted Subtitle Color:    #94A3B8  (Slate Grey)
```

---

## 3. The Closed-Loop Visual Self-Validation Protocol (Vision Loop)

Every diagram created or updated by `doc-arch-drawio` must pass an automated closed-loop visual QA cycle:

```text
[Author/Edit .drawio XML] 
           │
           ▼
[Headless Render to PNG] ──> python scripts/export_drawio_png.py <file.drawio> <file.png>
           │
           ▼
[Multi-Modal Vision Audit] ──> read_file(<file.png>)
           │
     ┌─────┴────────────────────────┐
   Passes QA?                      Fails QA? (Line collisions, text clipping)
     │                              │
     ▼                              ▼
[Finalize & Embed in Docs]    [Coordinate / Waypoint Nudge] (Retry budget i <= 3)
```

### Protocol Steps:
1. **XML Generation / Refactoring:** Author the `.drawio` XML adhering to the 16:9 canvas (e.g. 1600x920), 40px gutters, and explicit waypoints for cross-card or feedback paths.
2. **Headless PNG Compilation:** Execute the bundled headless CLI runner:
   ```powershell
   python "C:\Users\yelessaw\.gemini\skills\doc-arch-drawio\scripts\export_drawio_png.py" "<path_to_diagram.drawio>" "<path_to_output.png>"
   ```
3. **Multi-Modal Visual Inspection:** Call `read_file` on the resulting PNG to visually inspect the rendered artifact:
   - *Line Collision Audit:* Confirm no connector crosses through any unrelated card body or text label.
   - *Line Overlap Audit:* Confirm parallel connectors have distinct tracks with visible spacing.
   - *Text Legibility Audit:* Confirm all labels, subtitles, and badges are fully visible without truncation or clipping.
   - *Boundary Containment:* Confirm all cards reside cleanly within their swimlanes with at least 15px internal margin.
4. **Iterative Remediation ($i \le 3$):** If collisions or visual defects are detected:
   - Identify the colliding connector IDs and card coordinates.
   - Calculate waypoint coordinates that navigate around the obstacle card's bounding box (using top, bottom, or inter-column gutters).
   - Surgically update the XML geometry.
   - Re-run `export_drawio_png.py` and re-inspect until zero collisions are observed.
5. **Documentation Embedding:** Commit both `.drawio` and `.png` to the target architecture directory and reference the `.png` directly in markdown files (`HLD.md`).

---

## 4. Visual Quality Gate Checklist

Before publishing any architectural diagram, verify:
- [ ] **Zero Card Penetration:** Do all connector lines travel exclusively through background space/gutters without slicing through card bodies?
- [ ] **Zero Overlapping Parallel Lines:** Are concurrent flows visibly separated?
- [ ] **Word Count:** Are all nodes free of paragraph walls and bullet soup?
- [ ] **Canvas Ratio:** Is the canvas bounded to standard 16:9 or 16:10 aspect ratios (e.g. 1600x920)?
- [ ] **Readability at 100%:** Can every component title and badge be read cleanly?
- [ ] **Semantic Color Compliance:** Do green, amber, and coral connectors/cards strictly correspond to success, retry, and failure states?
