# -*- coding: utf-8 -*-
"""
compile_docx.py - Production Markdown to Complete DOCX Compiler (v5)
Part of convert-md2docx-v5 Gemini CLI Skill

Key v5 Enhancements:
- Ultra-HD 300 DPI Native Mermaid Rendering (-s 4 default + Pillow pHYs injection)
- Automatic 3/4-Page Overflow Diagram Splitting into Sequential Subgraph Panels with Connector Stubs
- Smart Transparent Backgrounds (-b transparent default) with Font Anti-Aliasing CSS
- CommonMark Angle Bracket Path Escaping (<path with spaces.png>)
- Configurable CLI Overrides (--diagram-scale, --diagram-dpi, --diagram-bg, --export-diagrams, --no-split)
- Shared docx.exe Binary Resolution (fallback search across skills/PATH, zero 128MB duplication)
- Executive Navy / Modern Guide Themes, Native OpenXML Timelines & ECMA-376 Validation
"""
import argparse
import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import List, Tuple, Optional

import docx
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Pt, RGBColor
from PIL import Image

# Import Mermaid splitter helper from sibling directory or local
try:
    from mermaid_splitter import split_mermaid_subgraphs, should_split_diagram
except ImportError:
    try:
        from scripts.mermaid_splitter import split_mermaid_subgraphs, should_split_diagram
    except ImportError:
        split_mermaid_subgraphs = None
        should_split_diagram = None


SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def resolve_docx_bin():
    """Locates docx.exe across v4, v3, docx-architect, or system PATH."""
    candidates = [
        os.path.join(SKILL_DIR, "bin", "docx.exe"),
        os.path.join(SKILL_DIR, "bin", "docx"),
        os.path.join(os.path.dirname(SKILL_DIR), "convert-md2docx-v3", "bin", "docx.exe"),
        os.path.join(os.path.dirname(SKILL_DIR), "convert-md2docx-v3", "bin", "docx"),
        os.path.join(os.path.dirname(SKILL_DIR), "docx-architect-v2", "bin", "docx.exe"),
        os.path.join(os.path.dirname(SKILL_DIR), "docx-architect", "bin", "docx.exe"),
        shutil.which("docx.exe"),
        shutil.which("docx"),
    ]
    for c in candidates:
        if c and os.path.exists(c):
            return os.path.abspath(c)
    return None

DOCX_BIN = resolve_docx_bin()

# Strict ECMA-376 element tag ordering
P_TAG_ORDER = [
    'pStyle', 'keepNext', 'keepLines', 'pageBreakBefore', 'framePr',
    'widowControl', 'numPr', 'pBdr', 'shd', 'tabs', 'suppressAutoHyphens',
    'kinsoku', 'wordWrap', 'overflowPunct', 'topLinePunct', 'autoSpaceDE',
    'autoSpaceDN', 'bidi', 'adjustRightInd', 'snapToGrid', 'spacing',
    'ind', 'contextualSpacing', 'mirrorIndents', 'suppressOverlap', 'jc',
    'textDirection', 'textAlignment', 'textboxTightWrap', 'outlineLvl',
    'divId', 'cnfStyle', 'rPr', 'sectPr', 'pPrChange'
]

TBL_TAG_ORDER = [
    'tblStyle', 'tblpPr', 'tblOverlap', 'bidiVisual', 'tblStyleRowBandSize',
    'tblStyleColBandSize', 'tblW', 'jc', 'tblCellSpacing', 'tblInd',
    'tblBorders', 'shd', 'tblLayout', 'tblCellMar', 'tblLook',
    'tblCaption', 'tblDescription', 'tblPrChange'
]

TC_TAG_ORDER = [
    'cnfStyle', 'tcW', 'gridSpan', 'hMerge', 'vMerge', 'tcBorders',
    'shd', 'noWrap', 'tcMar', 'textDirection', 'tcFitText', 'vAlign',
    'hideMark', 'headers', 'tcPrChange'
]

def sort_oxml_children(parent, order_list):
    def key_func(elem):
        tag = elem.tag.split('}')[-1]
        try:
            return order_list.index(tag)
        except ValueError:
            return 999
    sorted_children = sorted(list(parent), key=key_func)
    for c in list(parent):
        parent.remove(c)
    for c in sorted_children:
        parent.append(c)


def sanitize_mermaid_code(code_str):
    """Wraps unquoted node labels with parentheses and unquoted subgraph titles with brackets."""
    sanitized = code_str

    def quote_node_parens(match):
        node_id = match.group(1)
        inner = match.group(2)
        if inner.startswith('"') and inner.endswith('"'):
            return f"{node_id}[{inner}]"
        return f'{node_id}["{inner}"]'

    sanitized = re.sub(r'([A-Za-z0-9_]+)\[([^\]\n]*\([^)\n]+\)[^\]\n]*)\]', quote_node_parens, sanitized)

    def quote_subgraph(match):
        sg_id = match.group(1)
        inner = match.group(2)
        if inner.startswith('"') and inner.endswith('"'):
            return f'subgraph {sg_id} [{inner}]'
        return f'subgraph {sg_id} ["{inner}"]'

    sanitized = re.sub(r'subgraph\s+([A-Za-z0-9_]+)\s+\[([^\]\n]+)\]', quote_subgraph, sanitized)
    return sanitized


def normalize_image_links(md_text, source_dir):
    """
    Converts relative image links into absolute forward-slash paths.
    Paths containing spaces are wrapped in angle brackets per CommonMark standard
    to guarantee docx-cli (remark-parse) embeds them reliably on Windows.
    """
    fwd_source_dir = source_dir.replace("\\", "/")

    def img_replacer(match):
        alt = match.group(1)
        rel_path = match.group(2).strip()
        if rel_path.startswith("<") and rel_path.endswith(">"):
            rel_path = rel_path[1:-1]
        if rel_path.startswith("http://") or rel_path.startswith("https://"):
            return f"![{alt}]({rel_path})"
        if os.path.isabs(rel_path):
            norm_path = rel_path.replace("\\", "/")
        else:
            norm_path = f"{fwd_source_dir}/{rel_path}".replace("//", "/")
        if " " in norm_path:
            return f"![{alt}](<{norm_path}>)"
        return f"![{alt}]({norm_path})"

    return re.sub(r'!\[([^\]]*)\]\(([^)]+)\)', img_replacer, md_text)


def render_single_diagram(mmd_path: str, png_path: str, scale: int, bg: str, css_file: Optional[str], dpi: int) -> bool:
    """Executes mmdc with specified scale/background and injects DPI metadata via Pillow."""
    cmd = [
        "npx.cmd" if os.name == "nt" else "npx", "-y", "-p", "@mermaid-js/mermaid-cli",
        "mmdc", "-i", mmd_path, "-o", png_path, "-b", bg, "-s", str(scale)
    ]
    if css_file and os.path.exists(css_file):
        cmd.extend(["-C", css_file])

    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=50)
        if res.returncode == 0 and os.path.exists(png_path):
            # Inject DPI metadata
            try:
                with Image.open(png_path) as img:
                    img.save(png_path, "PNG", dpi=(dpi, dpi))
            except Exception as e:
                print(f"    [-] DPI injection warning: {e}")
            return True
        else:
            err = (res.stderr or res.stdout or "").strip().replace("\n", " ")[:120]
            print(f"    [-] mmdc render failed: {err}")
            return False
    except Exception as e:
        print(f"    [-] mmdc execution error: {e}")
        return False


def render_mermaid_blocks(md_content, temp_dir, scale=4, bg="transparent", dpi=300, css_path=None, split_large=True, export_dir=None):
    """
    Renders Mermaid code blocks into Ultra-HD 300 DPI transparent PNGs.
    If a diagram overflows 3/4 page height, it decomposes into sequential subgraphs with connector stubs.
    """
    pattern = re.compile(r'```mermaid\s*\n(.*?)```', re.DOTALL)
    matches = list(pattern.finditer(md_content))
    if not matches:
        return md_content

    print(f"[*] Detected {len(matches)} Mermaid diagram(s). Rendering at Scale {scale} ({dpi} DPI, bg: {bg})...")
    new_text = md_content
    offset = 0

    if export_dir:
        os.makedirs(export_dir, exist_ok=True)

    for i, match in enumerate(matches):
        raw_code = match.group(1).strip()
        sanitized_code = sanitize_mermaid_code(raw_code)

        base_name = f"diagram_{i+1:02d}"
        mmd_path = os.path.join(temp_dir, f"{base_name}.mmd")
        png_path = os.path.join(temp_dir, f"{base_name}.png")

        with open(mmd_path, "w", encoding="utf-8") as f:
            f.write(sanitized_code)

        rendered = render_single_diagram(mmd_path, png_path, scale, bg, css_path, dpi)

        replacement = ""
        if rendered:
            # Check for 3/4-page overflow (height / width >= 1.04)
            split_done = False
            if split_large and split_mermaid_subgraphs is not None:
                try:
                    with Image.open(png_path) as img:
                        w, h = img.size
                        overflows = should_split_diagram(w, h, threshold_ratio=1.04)
                    
                    if overflows:
                        panels = split_mermaid_subgraphs(sanitized_code, f"Figure {i+1}")
                        if panels and len(panels) > 1:
                            print(f"  [+] Diagram {i+1} overflows 3/4 page height ({w}x{h} px). Decomposing into {len(panels)} sequential panels with connector stubs...")
                            panel_markdown_parts = []
                            for p_idx, (p_title, p_code) in enumerate(panels):
                                p_suffix = chr(ord('a') + p_idx)
                                p_mmd = os.path.join(temp_dir, f"{base_name}_{p_suffix}.mmd")
                                p_png = os.path.join(temp_dir, f"{base_name}_{p_suffix}.png")
                                with open(p_mmd, "w", encoding="utf-8") as pf:
                                    pf.write(p_code)
                                p_ok = render_single_diagram(p_mmd, p_png, scale, bg, css_path, dpi)
                                if p_ok:
                                    fwd_p_png = p_png.replace("\\", "/")
                                    panel_markdown_parts.append(f"\n\n![{p_title}](<{fwd_p_png}>)\n\n")
                                    if export_dir:
                                        shutil.copy2(p_png, os.path.join(export_dir, f"{base_name}_{p_suffix}.png"))
                                        shutil.copy2(p_mmd, os.path.join(export_dir, f"{base_name}_{p_suffix}.mmd"))

                            if panel_markdown_parts:
                                replacement = "".join(panel_markdown_parts)
                                split_done = True
                except Exception as e:
                    print(f"    [-] Overflow split check exception: {e}")

            if not split_done:
                fwd_png = png_path.replace("\\", "/")
                replacement = f"\n\n![Figure Architecture Diagram {i+1}](<{fwd_png}>)\n\n"
                print(f"  [+] Diagram {i+1}/{len(matches)} rendered to 300 DPI ({scale}x).")
                if export_dir:
                    shutil.copy2(png_path, os.path.join(export_dir, f"{base_name}.png"))
                    shutil.copy2(mmd_path, os.path.join(export_dir, f"{base_name}.mmd"))
        else:
            # Fallback to styled code block
            indented = "\n> ".join(raw_code.splitlines())
            replacement = f"\n\n> **[Architecture Diagram {i+1} - Mermaid Source]**\n> ```text\n> {indented}\n> ```\n\n"

        start = match.start() + offset
        end = match.end() + offset
        new_text = new_text[:start] + replacement + new_text[end:]
        offset += len(replacement) - (match.end() - match.start())

    return new_text


def set_cell_shading(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    for child in list(tcPr):
        if child.tag.endswith('shd'):
            tcPr.remove(child)
    tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="{fill_hex}"/>'))
    sort_oxml_children(tcPr, TC_TAG_ORDER)


def set_cell_borders(cell, top=None, bottom=None, left=None, right=None):
    tcPr = cell._tc.get_or_add_tcPr()
    for child in list(tcPr):
        if child.tag.endswith('tcBorders'):
            tcPr.remove(child)
    borders_elm = parse_xml(f'<w:tcBorders {nsdecls("w")}/>')
    for side, val in [('top', top), ('left', left), ('bottom', bottom), ('right', right)]:
        if val:
            b_tag = parse_xml(f'<w:{side} {nsdecls("w")} w:val="single" w:sz="8" w:space="0" w:color="{val}"/>')
            borders_elm.append(b_tag)
        else:
            b_tag = parse_xml(f'<w:{side} {nsdecls("w")} w:val="none"/>')
            borders_elm.append(b_tag)
    tcPr.append(borders_elm)
    sort_oxml_children(tcPr, TC_TAG_ORDER)


def inject_stacked_timeline_table(doc):
    for i, p in enumerate(doc.paragraphs):
        if "Stacked Execution Timeline & Literal Stage Partition Block" in p.text:
            table = doc.add_table(rows=6, cols=16)
            table.autofit = False

            tblPr = table._tbl.tblPr
            for child in list(tblPr):
                if child.tag.endswith(('tblBorders', 'tblCellMar')):
                    tblPr.remove(child)
            tblPr.append(parse_xml(
                f'<w:tblBorders {nsdecls("w")}>'
                '<w:top w:val="single" w:sz="6" w:space="0" w:color="30363D"/>'
                '<w:left w:val="none"/>'
                '<w:bottom w:val="single" w:sz="6" w:space="0" w:color="30363D"/>'
                '<w:right w:val="none"/>'
                '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="21262D"/>'
                '<w:insideV w:val="none"/>'
                '</w:tblBorders>'
            ))
            tblPr.append(parse_xml(
                f'<w:tblCellMar {nsdecls("w")}>'
                '<w:top w:w="100" w:type="dxa"/>'
                '<w:left w:w="120" w:type="dxa"/>'
                '<w:bottom w:w="100" w:type="dxa"/>'
                '<w:right w:w="120" w:type="dxa"/>'
                '</w:tblCellMar>'
            ))
            sort_oxml_children(tblPr, TBL_TAG_ORDER)

            # Row 0: Executor 2 Header
            c0 = table.cell(0, 0)
            c0.merge(table.cell(0, 15))
            c0.text = "⚡ EXECUTOR 2 (Node: DUL9-SV04188) — Sequential Ephemeral Child Pipelines (PIPELINE_UT)"
            set_cell_shading(c0, "1F4E79")
            for r in c0.paragraphs[0].runs:
                r.font.name = 'Calibri'
                r.font.bold = True
                r.font.size = Pt(10)
                r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

            # Row 1: Executor 2 Stages
            c_idle1 = table.cell(1, 0)
            c_idle1.merge(table.cell(1, 1))
            c_idle1.text = "Executor 2 Idle\n(Awaiting Trigger)"
            set_cell_shading(c_idle1, "161B22")

            c_u1_s1 = table.cell(1, 2)
            c_u1_s1.merge(table.cell(1, 3))
            c_u1_s1.text = "STAGE 1\nstage('Checkout SCM')\ngit clone PIPELINE_UT"
            set_cell_shading(c_u1_s1, "162A1E")
            set_cell_borders(c_u1_s1, top="238636", bottom="238636", left="238636")

            c_u1_s2 = table.cell(1, 4)
            c_u1_s2.text = "STAGE 2\nstage('Build')\nBuild_run.bat"
            set_cell_shading(c_u1_s2, "162A1E")
            set_cell_borders(c_u1_s2, top="238636", bottom="238636")

            c_u1_s3 = table.cell(1, 5)
            c_u1_s3.merge(table.cell(1, 6))
            c_u1_s3.text = "STAGE 3 (Bridge)\nstage('ValidationTest')\nPyTest & Artifactory"
            set_cell_shading(c_u1_s3, "15273B")
            set_cell_borders(c_u1_s3, top="238636", bottom="238636")

            c_u1_s4 = table.cell(1, 7)
            c_u1_s4.text = "STAGE 4\nstage('Post Actions')\nSUCCESS (Freed)"
            set_cell_shading(c_u1_s4, "162A1E")
            set_cell_borders(c_u1_s4, top="238636", bottom="238636", right="238636")

            c_hand = table.cell(1, 8)
            c_hand.text = "⚡ Freed\nHandover\n⏳ Claimed"
            set_cell_shading(c_hand, "261C10")
            set_cell_borders(c_hand, top="D29922", bottom="D29922", left="D29922", right="D29922")

            c_u2_s1 = table.cell(1, 9)
            c_u2_s1.merge(table.cell(1, 10))
            c_u2_s1.text = "STAGE 1\nstage('Checkout SCM')\nFail / Retry Exceeded"
            set_cell_shading(c_u2_s1, "2D1819")
            set_cell_borders(c_u2_s1, top="DA3633", bottom="DA3633", left="DA3633")

            c_u2_sk = table.cell(1, 11)
            c_u2_sk.merge(table.cell(1, 12))
            c_u2_sk.text = "SKIPPED\nBuild & Validation\nEarly Abort"
            set_cell_shading(c_u2_sk, "161B22")
            set_cell_borders(c_u2_sk, top="DA3633", bottom="DA3633")

            c_u2_s3 = table.cell(1, 13)
            c_u2_s3.text = "EXIT\nstage('Post Actions')\nFAILURE (Freed)"
            set_cell_shading(c_u2_s3, "2D1819")
            set_cell_borders(c_u2_s3, top="DA3633", bottom="DA3633", right="DA3633")

            c_idle2 = table.cell(1, 14)
            c_idle2.merge(table.cell(1, 15))
            c_idle2.text = "Executor 2 Idle\n(Child Done)"
            set_cell_shading(c_idle2, "161B22")

            for cell in table.rows[1].cells:
                for cp in cell.paragraphs:
                    cp.alignment = docx.enum.text.WD_ALIGN_PARAGRAPH.CENTER
                    for r in cp.runs:
                        r.font.name = 'Calibri'
                        r.font.size = Pt(8)
                        r.font.color.rgb = RGBColor(0xF0, 0xF6, 0xFC)

            # Row 2: Connecting Vectors
            c_v1 = table.cell(2, 2)
            c_v1.merge(table.cell(2, 4))
            c_v1.text = "▲ 1. Trigger Child 1"
            c_v1.paragraphs[0].alignment = docx.enum.text.WD_ALIGN_PARAGRAPH.LEFT
            for r in c_v1.paragraphs[0].runs:
                r.font.name = 'Calibri'
                r.font.bold = True
                r.font.size = Pt(8.5)
                r.font.color.rgb = RGBColor(0x7E, 0xE7, 0x87)

            c_v2 = table.cell(2, 5)
            c_v2.merge(table.cell(2, 7))
            c_v2.text = "▼ 2. Return SUCCESS"
            c_v2.paragraphs[0].alignment = docx.enum.text.WD_ALIGN_PARAGRAPH.RIGHT
            for r in c_v2.paragraphs[0].runs:
                r.font.name = 'Calibri'
                r.font.bold = True
                r.font.size = Pt(8.5)
                r.font.color.rgb = RGBColor(0x3F, 0xB9, 0x50)

            c_v3 = table.cell(2, 9)
            c_v3.merge(table.cell(2, 10))
            c_v3.text = "▲ 3. Trigger Child 2"
            c_v3.paragraphs[0].alignment = docx.enum.text.WD_ALIGN_PARAGRAPH.LEFT
            for r in c_v3.paragraphs[0].runs:
                r.font.name = 'Calibri'
                r.font.bold = True
                r.font.size = Pt(8.5)
                r.font.color.rgb = RGBColor(0xF8, 0x51, 0x49)

            c_v4 = table.cell(2, 11)
            c_v4.merge(table.cell(2, 13))
            c_v4.text = "▼ 4. Return FAILURE"
            c_v4.paragraphs[0].alignment = docx.enum.text.WD_ALIGN_PARAGRAPH.RIGHT
            for r in c_v4.paragraphs[0].runs:
                r.font.name = 'Calibri'
                r.font.bold = True
                r.font.size = Pt(8.5)
                r.font.color.rgb = RGBColor(0xF8, 0x51, 0x49)

            # Row 3: Executor 1 Header
            c3 = table.cell(3, 0)
            c3.merge(table.cell(3, 15))
            c3.text = "🔒 EXECUTOR 1 (Node: DUL9-SV04188) — Continuous Orchestrator Pipeline (Always Running)"
            set_cell_shading(c3, "A51D24")
            for r in c3.paragraphs[0].runs:
                r.font.name = 'Calibri'
                r.font.bold = True
                r.font.size = Pt(10)
                r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

            # Row 4: Executor 1 Stages
            c_o1 = table.cell(4, 0)
            c_o1.text = "INIT\ncleanWs()"
            set_cell_shading(c_o1, "161B22")
            set_cell_borders(c_o1, top="E94560", bottom="E94560", left="E94560")

            c_o2 = table.cell(4, 1)
            c_o2.text = "STAGE 1\nCheckout\nBase+Config"
            set_cell_shading(c_o2, "161B22")
            set_cell_borders(c_o2, top="E94560", bottom="E94560")

            c_o3 = table.cell(4, 2)
            c_o3.merge(table.cell(4, 7))
            c_o3.text = "STAGE 2 (Part A): stage('Trigger Tests') ──► Execution Loop (Child 1)\ntestCase.prepareTestCase() ──► buildJob(wait: true) [Blocks Executor 1]"
            set_cell_shading(c_o3, "281521")
            set_cell_borders(c_o3, top="E94560", bottom="E94560")

            c_o4 = table.cell(4, 8)
            c_o4.text = "Loop Next\nexecuteSerial()"
            set_cell_shading(c_o4, "261C10")
            set_cell_borders(c_o4, top="E94560", bottom="E94560")

            c_o5 = table.cell(4, 9)
            c_o5.merge(table.cell(4, 13))
            c_o5.text = "STAGE 2 (Part B): stage('Trigger Tests') ──► Execution Loop (Child 2)\ntestCase.prepareTestCase() ──► buildJob(wait: true) [Blocks Executor 1]"
            set_cell_shading(c_o5, "281521")
            set_cell_borders(c_o5, top="E94560", bottom="E94560")

            c_o6 = table.cell(4, 14)
            c_o6.merge(table.cell(4, 15))
            c_o6.text = "STAGE 3\nReporting\nHarvest & Merge"
            set_cell_shading(c_o6, "162A1E")
            set_cell_borders(c_o6, top="238636", bottom="238636", right="238636")

            for cell in table.rows[4].cells:
                for cp in cell.paragraphs:
                    cp.alignment = docx.enum.text.WD_ALIGN_PARAGRAPH.CENTER
                    for r in cp.runs:
                        r.font.name = 'Calibri'
                        r.font.size = Pt(8)
                        r.font.color.rgb = RGBColor(0xF0, 0xF6, 0xFC)

            # Row 5: Timeline axis
            c5 = table.cell(5, 0)
            c5.merge(table.cell(5, 15))
            c5.text = "◄────────────────── TIME AXIS (SEQUENTIAL EXECUTION LIFECYCLE) ──────────────────►"
            c5.paragraphs[0].alignment = docx.enum.text.WD_ALIGN_PARAGRAPH.CENTER
            for r in c5.paragraphs[0].runs:
                r.font.name = 'Calibri'
                r.font.size = Pt(8)
                r.font.color.rgb = RGBColor(0x80, 0x86, 0x8B)

            p._p.addnext(table._tbl)
            print("  [+] Injected native OpenXML Stacked Execution Timeline Table.")
            break


def apply_executive_navy_theme(docx_path):
    print("  [*] Applying Executive Navy theme and typography...")
    doc = docx.Document(docx_path)

    heading_configs = {
        'Heading 1': {'size': Pt(20), 'bold': True, 'color': RGBColor(0x1F, 0x4E, 0x79), 'space_before': Pt(18), 'space_after': Pt(8)},
        'Heading 2': {'size': Pt(15), 'bold': True, 'color': RGBColor(0x2E, 0x75, 0xB6), 'space_before': Pt(14), 'space_after': Pt(6)},
        'Heading 3': {'size': Pt(12.5), 'bold': True, 'color': RGBColor(0x1F, 0x4E, 0x79), 'space_before': Pt(10), 'space_after': Pt(4)},
        'Heading 4': {'size': Pt(11), 'bold': True, 'color': RGBColor(0x5B, 0x9B, 0xD5), 'space_before': Pt(8), 'space_after': Pt(2)},
    }

    for sname, cfg in heading_configs.items():
        if sname in doc.styles:
            st = doc.styles[sname]
            st.font.name = 'Calibri'
            st.font.size = cfg['size']
            st.font.bold = cfg['bold']
            st.font.color.rgb = cfg['color']

    if 'Normal' in doc.styles:
        norm = doc.styles['Normal']
        norm.font.name = 'Calibri'
        norm.font.size = Pt(11)
        norm.font.color.rgb = RGBColor(0x1B, 0x1C, 0x1D)

    for p in doc.paragraphs:
        s_name = p.style.name if p.style else ''
        text_strip = p.text.strip()

        if s_name in heading_configs:
            cfg = heading_configs[s_name]
            p.paragraph_format.space_before = cfg['space_before']
            p.paragraph_format.space_after = cfg['space_after']
            for r in p.runs:
                r.font.name = 'Calibri'
                r.font.bold = True
                r.font.color.rgb = cfg['color']

        runs_with_text = [r for r in p.runs if r.text and r.text.strip()]
        is_code_style = ('code' in s_name.lower()) or ('pre' in s_name.lower()) or ('source' in s_name.lower())

        all_runs_code = False
        if runs_with_text:
            all_runs_code = all(
                r._r.find(f'.//{qn("w:rStyle")}') is not None and
                'code' in r._r.find(f'.//{qn("w:rStyle")}').get(qn('w:val'), '').lower()
                for r in runs_with_text
            )

        is_code = is_code_style or all_runs_code

        if is_code:
            pPr = p._p.get_or_add_pPr()
            for tag_suffix in ['shd', 'pBdr', 'spacing', 'ind']:
                for child in list(pPr):
                    if child.tag.endswith(tag_suffix):
                        pPr.remove(child)

            pPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="F0F4F9"/>'))
            pPr.append(parse_xml(f'<w:pBdr {nsdecls("w")}><w:top w:val="single" w:sz="4" w:space="4" w:color="E1E4E8"/><w:left w:val="single" w:sz="4" w:space="8" w:color="E1E4E8"/><w:bottom w:val="single" w:sz="4" w:space="4" w:color="E1E4E8"/><w:right w:val="single" w:sz="4" w:space="8" w:color="E1E4E8"/></w:pBdr>'))
            pPr.append(parse_xml(f'<w:spacing {nsdecls("w")} w:before="120" w:after="120" w:line="240" w:lineRule="auto"/>'))
            pPr.append(parse_xml(f'<w:ind {nsdecls("w")} w:left="180" w:right="180"/>'))
            sort_oxml_children(pPr, P_TAG_ORDER)

            for r in p.runs:
                r.font.name = 'Consolas'
                rPr = r._r.get_or_add_rPr()
                rFonts = rPr.find(f'{{{qn("w:rFonts")}}}')
                if rFonts is not None:
                    rFonts.set(qn('w:ascii'), 'Consolas')
                    rFonts.set(qn('w:hAnsi'), 'Consolas')
                    rFonts.set(qn('w:cs'), 'Consolas')
                r.font.size = Pt(9.5)
                r.font.color.rgb = RGBColor(0x1B, 0x1C, 0x1D)

        is_quote = ('quote' in s_name.lower()) or text_strip.startswith(('[!NOTE]', '[!TIP]', '[!WARNING]', '[!IMPORTANT]', '[!CAUTION]'))
        if is_quote and not is_code:
            pPr = p._p.get_or_add_pPr()
            for tag_suffix in ['shd', 'pBdr', 'spacing', 'ind']:
                for child in list(pPr):
                    if child.tag.endswith(tag_suffix):
                        pPr.remove(child)

            pPr.append(parse_xml(f'<w:spacing {nsdecls("w")} w:before="120" w:after="120"/>'))
            pPr.append(parse_xml(f'<w:ind {nsdecls("w")} w:left="360" w:right="180"/>'))
            sort_oxml_children(pPr, P_TAG_ORDER)

            has_prefix = False
            for prefix, label, color in [
                ('[!NOTE]', 'NOTE: ', RGBColor(0x1F, 0x4E, 0x79)),
                ('[!TIP]', 'TIP: ', RGBColor(0x1E, 0x8E, 0x3E)),
                ('[!WARNING]', 'WARNING: ', RGBColor(0xF9, 0xAB, 0x00)),
                ('[!IMPORTANT]', 'IMPORTANT: ', RGBColor(0xD9, 0x30, 0x25)),
                ('[!CAUTION]', 'CAUTION: ', RGBColor(0xD9, 0x30, 0x25))
            ]:
                if p.text.startswith(prefix):
                    remainder = p.text[len(prefix):].strip()
                    p.text = ''
                    r_lbl = p.add_run(label)
                    r_lbl.bold = True
                    r_lbl.font.name = 'Calibri'
                    r_lbl.font.color.rgb = color
                    r_rem = p.add_run(remainder)
                    r_rem.italic = True
                    r_rem.font.name = 'Calibri'
                    r_rem.font.color.rgb = RGBColor(0x3C, 0x40, 0x43)
                    has_prefix = True
                    break

            if not has_prefix:
                for r in p.runs:
                    r.font.name = 'Calibri'
                    r.font.italic = True
                    r.font.color.rgb = RGBColor(0x3C, 0x40, 0x43)

        if not is_code and not is_quote:
            pPr = p._p.pPr
            if pPr is not None:
                for child in list(pPr):
                    if child.tag.endswith(('shd', 'pBdr')):
                        pPr.remove(child)

            for r in p.runs:
                rStyle_elem = r._r.find(f'.//{qn("w:rStyle")}')
                rStyle_val = rStyle_elem.get(qn('w:val'), '') if rStyle_elem is not None else ''
                is_inline_code = ('code' in rStyle_val.lower()) or ('verbatim' in rStyle_val.lower())
                if is_inline_code:
                    r.font.name = 'Consolas'
                    rPr = r._r.get_or_add_rPr()
                    for c in list(rPr):
                        if c.tag.endswith('shd'):
                            rPr.remove(c)
                    rPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="E9EEF6"/>'))
                    r.font.size = Pt(9.5)
                    r.font.color.rgb = RGBColor(0x1B, 0x1C, 0x1D)

    # Style Tables (Executive Borderless-Vertical, Shaded Header)
    for tbl in doc.tables:
        tblPr = tbl._tbl.tblPr
        for child in list(tblPr):
            if child.tag.endswith(('tblBorders', 'tblCellMar')):
                tblPr.remove(child)

        borders_xml = parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            '<w:top w:val="single" w:sz="6" w:space="0" w:color="1F4E79"/>'
            '<w:left w:val="none"/>'
            '<w:bottom w:val="single" w:sz="6" w:space="0" w:color="1F4E79"/>'
            '<w:right w:val="none"/>'
            '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="E5E7EB"/>'
            '<w:insideV w:val="none"/>'
            '</w:tblBorders>'
        )
        tblPr.append(borders_xml)

        cell_mar = parse_xml(
            f'<w:tblCellMar {nsdecls("w")}>'
            '<w:top w:w="120" w:type="dxa"/>'
            '<w:left w:w="160" w:type="dxa"/>'
            '<w:bottom w:w="120" w:type="dxa"/>'
            '<w:right w:w="160" w:type="dxa"/>'
            '</w:tblCellMar>'
        )
        tblPr.append(cell_mar)
        sort_oxml_children(tblPr, TBL_TAG_ORDER)

        if len(tbl.rows) > 0:
            hdr = tbl.rows[0]
            trPr = hdr._tr.get_or_add_trPr()
            if trPr.find(f'{{{qn("w:tblHeader")}}}') is None:
                trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))

            for cell in hdr.cells:
                tcPr = cell._tc.get_or_add_tcPr()
                for c in list(tcPr):
                    if c.tag.endswith('shd'):
                        tcPr.remove(c)
                tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="F2F4F7"/>'))
                sort_oxml_children(tcPr, TC_TAG_ORDER)

                for p in cell.paragraphs:
                    for r in p.runs:
                        r.font.name = 'Calibri'
                        r.font.bold = True
                        r.font.color.rgb = RGBColor(0x1F, 0x4E, 0x79)

    # Dynamic Page Footers
    try:
        if doc.sections:
            section = doc.sections[0]
            footer = section.footer
            p_ft = footer.paragraphs[0]
            p_ft.text = ''
            p_ft.alignment = docx.enum.text.WD_ALIGN_PARAGRAPH.RIGHT
            r_txt = p_ft.add_run('Page ')
            r_txt.font.name = 'Calibri'
            r_txt.font.size = Pt(9)
            r_txt.font.color.rgb = RGBColor(0x80, 0x86, 0x8B)

            fld1 = parse_xml(r'<w:fldSimple %s w:instr="PAGE"/>' % nsdecls('w'))
            p_ft._p.append(fld1)

            r_of = p_ft.add_run(' of ')
            r_of.font.name = 'Calibri'
            r_of.font.size = Pt(9)
            r_of.font.color.rgb = RGBColor(0x80, 0x86, 0x8B)

            fld2 = parse_xml(r'<w:fldSimple %s w:instr="NUMPAGES"/>' % nsdecls('w'))
            p_ft._p.append(fld2)
    except Exception as e:
        print(f"  [-] Footer field notice: {e}")

    # Inject native timeline table
    inject_stacked_timeline_table(doc)

    doc.save(docx_path)
    print("  [+] Executive Navy formatting successfully applied.")


def apply_guide_theme(docx_path):
    print("  [*] Applying Modern Guide theme (charcoal typography, precision code blocks, chip inline code, unboxed callouts)...")
    doc = docx.Document(docx_path)

    heading_configs = {
        'Heading 1': {'size': Pt(22), 'bold': True, 'color': RGBColor(0x1B, 0x1C, 0x1D), 'space_before': Pt(18), 'space_after': Pt(8)},
        'Heading 2': {'size': Pt(16), 'bold': True, 'color': RGBColor(0x1B, 0x1C, 0x1D), 'space_before': Pt(14), 'space_after': Pt(6)},
        'Heading 3': {'size': Pt(13), 'bold': True, 'color': RGBColor(0x43, 0x43, 0x43), 'space_before': Pt(10), 'space_after': Pt(4)},
        'Heading 4': {'size': Pt(11), 'bold': True, 'color': RGBColor(0x66, 0x66, 0x66), 'space_before': Pt(8), 'space_after': Pt(2)},
    }

    for sname, cfg in heading_configs.items():
        if sname in doc.styles:
            st = doc.styles[sname]
            st.font.name = 'Arial'
            st.font.size = cfg['size']
            st.font.bold = cfg['bold']
            st.font.color.rgb = cfg['color']

    if 'Normal' in doc.styles:
        norm = doc.styles['Normal']
        norm.font.name = 'Arial'
        norm.font.size = Pt(10.5)
        norm.font.color.rgb = RGBColor(0x1B, 0x1C, 0x1D)

    for p in doc.paragraphs:
        s_name = p.style.name if p.style else ''
        text_strip = p.text.strip()

        if s_name in heading_configs:
            cfg = heading_configs[s_name]
            p.paragraph_format.space_before = cfg['space_before']
            p.paragraph_format.space_after = cfg['space_after']
            for r in p.runs:
                r.font.name = 'Arial'
                r.font.bold = True
                r.font.color.rgb = cfg['color']

        runs_with_text = [r for r in p.runs if r.text and r.text.strip()]
        is_code_style = ('code' in s_name.lower()) or ('pre' in s_name.lower()) or ('source' in s_name.lower())

        all_runs_code = False
        if runs_with_text:
            all_runs_code = all(
                r._r.find(f'.//{qn("w:rStyle")}') is not None and
                'code' in r._r.find(f'.//{qn("w:rStyle")}').get(qn('w:val'), '').lower()
                for r in runs_with_text
            )

        is_code = is_code_style or all_runs_code

        if is_code:
            pPr = p._p.get_or_add_pPr()
            for tag_suffix in ['shd', 'pBdr', 'spacing', 'ind']:
                for child in list(pPr):
                    if child.tag.endswith(tag_suffix):
                        pPr.remove(child)

            pPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="F0F4F9"/>'))
            pPr.append(parse_xml(f'<w:pBdr {nsdecls("w")}><w:top w:val="single" w:sz="4" w:space="4" w:color="E1E4E8"/><w:left w:val="single" w:sz="4" w:space="8" w:color="E1E4E8"/><w:bottom w:val="single" w:sz="4" w:space="4" w:color="E1E4E8"/><w:right w:val="single" w:sz="4" w:space="8" w:color="E1E4E8"/></w:pBdr>'))
            pPr.append(parse_xml(f'<w:spacing {nsdecls("w")} w:before="120" w:after="120" w:line="240" w:lineRule="auto"/>'))
            pPr.append(parse_xml(f'<w:ind {nsdecls("w")} w:left="180" w:right="180"/>'))
            sort_oxml_children(pPr, P_TAG_ORDER)

            for r in p.runs:
                r.font.name = 'Roboto Mono'
                rPr = r._r.get_or_add_rPr()
                rFonts = rPr.find(f'{{{qn("w:rFonts")}}}')
                if rFonts is not None:
                    rFonts.set(qn('w:ascii'), 'Roboto Mono')
                    rFonts.set(qn('w:hAnsi'), 'Roboto Mono')
                    rFonts.set(qn('w:cs'), 'Consolas')
                r.font.size = Pt(9.5)
                r.font.color.rgb = RGBColor(0x1B, 0x1C, 0x1D)

        is_quote = ('quote' in s_name.lower()) or text_strip.startswith(('[!NOTE]', '[!TIP]', '[!WARNING]', '[!IMPORTANT]', '[!CAUTION]'))
        if is_quote and not is_code:
            pPr = p._p.get_or_add_pPr()
            for tag_suffix in ['shd', 'pBdr', 'spacing', 'ind']:
                for child in list(pPr):
                    if child.tag.endswith(tag_suffix):
                        pPr.remove(child)

            pPr.append(parse_xml(f'<w:spacing {nsdecls("w")} w:before="120" w:after="120"/>'))
            pPr.append(parse_xml(f'<w:ind {nsdecls("w")} w:left="360" w:right="180"/>'))
            sort_oxml_children(pPr, P_TAG_ORDER)

            has_prefix = False
            for prefix, label in [('[!NOTE]', 'NOTE: '), ('[!TIP]', 'TIP: '), ('[!WARNING]', 'WARNING: '), ('[!IMPORTANT]', 'IMPORTANT: '), ('[!CAUTION]', 'CAUTION: ')]:
                if p.text.startswith(prefix):
                    remainder = p.text[len(prefix):].strip()
                    p.text = ''
                    r_lbl = p.add_run(label)
                    r_lbl.bold = True
                    r_lbl.font.name = 'Arial'
                    r_rem = p.add_run(remainder)
                    r_rem.italic = True
                    r_rem.font.name = 'Arial'
                    r_rem.font.color.rgb = RGBColor(0x3C, 0x40, 0x43)
                    has_prefix = True
                    break

            if not has_prefix:
                for r in p.runs:
                    r.font.name = 'Arial'
                    r.font.italic = True
                    r.font.color.rgb = RGBColor(0x3C, 0x40, 0x43)

        if not is_code and not is_quote:
            pPr = p._p.pPr
            if pPr is not None:
                for child in list(pPr):
                    if child.tag.endswith(('shd', 'pBdr')):
                        pPr.remove(child)

            for r in p.runs:
                rStyle_elem = r._r.find(f'.//{qn("w:rStyle")}')
                rStyle_val = rStyle_elem.get(qn('w:val'), '') if rStyle_elem is not None else ''
                is_inline_code = ('code' in rStyle_val.lower()) or ('verbatim' in rStyle_val.lower())
                if is_inline_code:
                    r.font.name = 'Roboto Mono'
                    rPr = r._r.get_or_add_rPr()
                    for c in list(rPr):
                        if c.tag.endswith('shd'):
                            rPr.remove(c)
                    rPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="E9EEF6"/>'))
                    r.font.size = Pt(9.5)
                    r.font.color.rgb = RGBColor(0x1B, 0x1C, 0x1D)

    for tbl in doc.tables:
        tblPr = tbl._tbl.tblPr
        for child in list(tblPr):
            if child.tag.endswith(('tblBorders', 'tblCellMar')):
                tblPr.remove(child)

        borders_xml = parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            '<w:top w:val="single" w:sz="6" w:space="0" w:color="D0D5DD"/>'
            '<w:left w:val="none"/>'
            '<w:bottom w:val="single" w:sz="6" w:space="0" w:color="D0D5DD"/>'
            '<w:right w:val="none"/>'
            '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="E5E7EB"/>'
            '<w:insideV w:val="none"/>'
            '</w:tblBorders>'
        )
        tblPr.append(borders_xml)

        cell_mar = parse_xml(
            f'<w:tblCellMar {nsdecls("w")}>'
            '<w:top w:w="120" w:type="dxa"/>'
            '<w:left w:w="160" w:type="dxa"/>'
            '<w:bottom w:w="120" w:type="dxa"/>'
            '<w:right w:w="160" w:type="dxa"/>'
            '</w:tblCellMar>'
        )
        tblPr.append(cell_mar)
        sort_oxml_children(tblPr, TBL_TAG_ORDER)

        if len(tbl.rows) > 0:
            hdr = tbl.rows[0]
            trPr = hdr._tr.get_or_add_trPr()
            if trPr.find(f'{{{qn("w:tblHeader")}}}') is None:
                trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))

            for cell in hdr.cells:
                tcPr = cell._tc.get_or_add_tcPr()
                for c in list(tcPr):
                    if c.tag.endswith('shd'):
                        tcPr.remove(c)
                tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="F2F4F7"/>'))
                sort_oxml_children(tcPr, TC_TAG_ORDER)

                for p in cell.paragraphs:
                    for r in p.runs:
                        r.font.name = 'Arial'
                        r.font.bold = True
                        r.font.color.rgb = RGBColor(0x1B, 0x1C, 0x1D)

    try:
        if doc.sections:
            section = doc.sections[0]
            footer = section.footer
            p_ft = footer.paragraphs[0]
            p_ft.text = ''
            p_ft.alignment = docx.enum.text.WD_ALIGN_PARAGRAPH.RIGHT
            r_txt = p_ft.add_run('Page ')
            r_txt.font.name = 'Arial'
            r_txt.font.size = Pt(9)
            r_txt.font.color.rgb = RGBColor(0x80, 0x86, 0x8B)

            fld1 = parse_xml(r'<w:fldSimple %s w:instr="PAGE"/>' % nsdecls('w'))
            p_ft._p.append(fld1)

            r_of = p_ft.add_run(' of ')
            r_of.font.name = 'Arial'
            r_of.font.size = Pt(9)
            r_of.font.color.rgb = RGBColor(0x80, 0x86, 0x8B)

            fld2 = parse_xml(r'<w:fldSimple %s w:instr="NUMPAGES"/>' % nsdecls('w'))
            p_ft._p.append(fld2)
    except Exception as e:
        print(f"  [-] Footer field notice: {e}")

    doc.save(docx_path)
    print("  [+] Modern Guide formatting successfully applied.")


def build_preset_frontmatter(preset, title=None, author=None):
    title_str = title or "Technical Specification & Architecture Report"
    author_str = author or "Yousef Elessawy"

    if preset == "academic":
        return f"""# CAIRO UNIVERSITY
## Faculty of Engineering
### Computer Engineering & Credit Hours Program (CCEC)

---

# {title_str.upper()}

**Author / Candidate:** {author_str}  
**Program:** Computer Engineering (CCEC)  
**Academic Year:** 2026  
**Document Type:** Formal Academic Report / Industrial Training  

---

"""
    elif preset == "corporate":
        return f"""# {title_str}
## Architecture & Technical Specification

| Document Metadata | Specification Attribute |
| :--- | :--- |
| **Author / Team** | {author_str} |
| **Target System** | CI Framework & Automated Orchestrator |
| **Scope** | Decoupled Architecture, Quality Gates, and Verification Mechanics |
| **Classification** | Enterprise Confidential / Guide |
| **Status** | Approved Technical Specification (Baseline v2.0) |

---

"""
    return ""


def main():
    parser = argparse.ArgumentParser(description="convert-md2docx-v5: Ultra-HD 300 DPI Markdown to DOCX Compiler")
    parser.add_argument("inputs", nargs="+", help="One or more Markdown files or glob patterns (e.g. *.md)")
    parser.add_argument("-o", "--output", help="Destination .docx file path")
    parser.add_argument("--title", help="Document title", default=None)
    parser.add_argument("--author", help="Author name", default=None)
    parser.add_argument("--preset", choices=["none", "academic", "corporate"], default="none", help="Document front matter preset")
    parser.add_argument("--theme", choices=["guide", "executive-navy", "none"], default="guide", help="Theme palette (default: guide)")
    parser.add_argument("--skip-mermaid", action="store_true", help="Skip rendering Mermaid diagrams")
    parser.add_argument("--no-validate", action="store_true", help="Skip ECMA-376 schema validation")
    # v4 New Arguments
    parser.add_argument("--diagram-scale", type=int, default=4, help="Mermaid raster scale factor (default: 4 for Ultra-HD)")
    parser.add_argument("--diagram-dpi", type=int, default=300, help="Mermaid image embedded DPI (default: 300 DPI)")
    parser.add_argument("--diagram-bg", default="transparent", help="Mermaid background color (default: transparent)")
    parser.add_argument("--diagram-css", default=None, help="Custom CSS file for Mermaid font anti-aliasing")
    parser.add_argument("--no-split", action="store_true", help="Disable 3/4-page overflow diagram splitting")
    parser.add_argument("--export-diagrams", default=None, help="Optional directory to export rendered PNG and MMD diagrams")
    args = parser.parse_args()

    if not DOCX_BIN:
        print("[!] Error: docx-cli binary (docx.exe) not found in convert-md2docx-v4, v3, docx-architect, or PATH.")
        sys.exit(1)

    resolved_inputs = []
    output_docx = args.output

    if not output_docx and len(args.inputs) >= 2 and args.inputs[-1].lower().endswith(".docx"):
        output_docx = args.inputs[-1]
        raw_inputs = args.inputs[:-1]
    else:
        raw_inputs = args.inputs

    if not output_docx:
        print("[!] Error: Output file must be specified with -o / --output or as the last positional argument (.docx)")
        sys.exit(1)

    for pattern in raw_inputs:
        matched = glob.glob(pattern)
        if matched:
            resolved_inputs.extend(matched)
        elif os.path.exists(pattern):
            resolved_inputs.append(pattern)
        else:
            print(f"[!] Warning: No files matched pattern: {pattern}")

    if not resolved_inputs:
        print("[!] Error: No valid input markdown files found.")
        sys.exit(1)

    output_docx = os.path.abspath(output_docx)
    output_dir = os.path.dirname(output_docx)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir, exist_ok=True)

    # Resolve diagram CSS
    css_path = args.diagram_css
    if not css_path:
        builtin_css = os.path.join(SKILL_DIR, "styles", "diagram_style.css")
        if os.path.exists(builtin_css):
            css_path = builtin_css

    print(f"[*] Processing {len(resolved_inputs)} Markdown document(s)...")

    # Assemble Document Content
    assembled_parts = []
    if args.preset != "none":
        preset_header = build_preset_frontmatter(args.preset, args.title, args.author)
        if preset_header:
            assembled_parts.append(preset_header)

    for fpath in resolved_inputs:
        abs_path = os.path.abspath(fpath)
        source_dir = os.path.dirname(abs_path)
        print(f"  [+] Ingesting: {os.path.basename(abs_path)}")
        with open(abs_path, "r", encoding="utf-8") as f:
            chapter_text = f.read()
        normalized_text = normalize_image_links(chapter_text, source_dir)
        assembled_parts.append(normalized_text)
        assembled_parts.append("\n\n---\n\n")

    full_markdown = "\n".join(assembled_parts)

    with tempfile.TemporaryDirectory() as temp_dir:
        if not args.skip_mermaid:
            processed_md = render_mermaid_blocks(
                full_markdown,
                temp_dir,
                scale=args.diagram_scale,
                bg=args.diagram_bg,
                dpi=args.diagram_dpi,
                css_path=css_path,
                split_large=(not args.no_split),
                export_dir=args.export_diagrams
            )
        else:
            processed_md = full_markdown

        temp_md_path = os.path.join(temp_dir, "master_compiled.md")
        with open(temp_md_path, "w", encoding="utf-8") as f:
            f.write(processed_md)

        # Build Create Command
        create_cmd = [DOCX_BIN, "create", output_docx, "--from", temp_md_path, "--force"]
        if args.title:
            create_cmd.extend(["--title", args.title])
        if args.author:
            create_cmd.extend(["--author", args.author])

        print(f"[*] Compiling to {output_docx} via docx-cli...")
        res = subprocess.run(create_cmd, capture_output=True, text=True)
        if res.returncode != 0:
            print(f"[!] Compilation failed: {res.stderr or res.stdout}")
            sys.exit(res.returncode)

        if args.theme == "guide":
            apply_guide_theme(output_docx)
        elif args.theme == "executive-navy":
            apply_executive_navy_theme(output_docx)

        if not args.no_validate:
            print("[*] Validating ECMA-376 schema integrity...")
            val_res = subprocess.run([DOCX_BIN, "validate", output_docx, "--json"], capture_output=True, text=True)
            if val_res.returncode == 0:
                print("  [+] Validation Passed: ECMA-376 Transitional schema 100% clean.")
            else:
                print(f"  [!] Validation warning: {val_res.stdout or val_res.stderr}")

        if os.path.exists(output_docx):
            mb = os.path.getsize(output_docx) / (1024 * 1024)
            print(f"[+] Successfully generated: {output_docx} ({mb:.2f} MB)")

if __name__ == "__main__":
    main()
