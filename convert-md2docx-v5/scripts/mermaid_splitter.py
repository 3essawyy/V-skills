# -*- coding: utf-8 -*-
"""
mermaid_splitter.py - Intelligent Mermaid Subgraph Partitioning & Overflow Protection
Part of convert-md2docx-v4 Gemini CLI Skill

Decomposes tall/overflowing Mermaid flowcharts into sequential, readable figure panels
with cross-subgraph connector stubs so architectural flow remains continuous across pages.
"""
import re
from typing import List, Tuple, Optional, Dict, Set


def extract_preamble_and_styles(mermaid_code: str) -> Tuple[str, List[str]]:
    """Extracts init directives, flowchart direction, and classDef / linkStyle declarations."""
    lines = mermaid_code.strip().splitlines()
    preamble_lines = []
    style_lines = []

    for line in lines:
        stripped = line.strip()
        if stripped.startswith("%%"):
            preamble_lines.append(stripped)
        elif re.match(r"^(flowchart|graph)\s+[A-Za-z]+", stripped):
            preamble_lines.append(stripped)
        elif stripped.startswith("classDef ") or stripped.startswith("linkStyle "):
            style_lines.append(stripped)

    # Ensure at least a default flowchart declaration if not found
    has_flowchart = any(re.match(r"^(flowchart|graph)\s+", p) for p in preamble_lines)
    if not has_flowchart:
        preamble_lines.append("flowchart TB")

    return "\n".join(preamble_lines), style_lines


def parse_subgraphs(mermaid_code: str) -> List[Dict]:
    """
    Parses top-level subgraphs and their raw body text, titles, and internal node identifiers.
    """
    lines = mermaid_code.splitlines()
    subgraphs = []
    current_sg = None
    depth = 0

    sg_start_pattern = re.compile(r"^\s*subgraph\s+([A-Za-z0-9_]+)(?:\s+\[(.*?)\])?\s*$", re.IGNORECASE)
    node_pattern = re.compile(r"([A-Za-z0-9_]+)\s*(\[|\(|\{|\>|\-\-)")

    for line in lines:
        stripped = line.strip()
        if stripped.startswith("%%") or re.match(r"^(flowchart|graph)\s+", stripped):
            continue

        start_match = sg_start_pattern.match(line)
        if start_match and depth == 0:
            sg_id = start_match.group(1)
            raw_title = start_match.group(2)
            title = raw_title.strip('"\'') if raw_title else sg_id
            current_sg = {
                "id": sg_id,
                "title": title,
                "lines": [],
                "nodes": set()
            }
            depth = 1
            continue

        if re.match(r"^\s*subgraph\b", stripped, re.IGNORECASE):
            depth += 1
            if current_sg:
                current_sg["lines"].append(line)
            continue

        if stripped == "end":
            depth -= 1
            if depth == 0 and current_sg:
                subgraphs.append(current_sg)
                current_sg = None
                continue
            elif current_sg:
                current_sg["lines"].append(line)
                continue

        if current_sg:
            current_sg["lines"].append(line)
            # Find nodes in this line
            for n_match in node_pattern.finditer(line):
                n_id = n_match.group(1)
                if n_id.lower() not in ("subgraph", "direction", "end", "classdef", "linkstyle"):
                    current_sg["nodes"].add(n_id)

    return subgraphs


def parse_all_edges(mermaid_code: str) -> List[Dict]:
    """
    Extracts all edges: source, target, arrow type, and label.
    Supports standard Mermaid arrow patterns: -->, ==> , -.-> , etc.
    """
    edge_pattern = re.compile(
        r"([A-Za-z0-9_]+)\s*([-=.]{1,2}>|==>|-.->)\s*(?:\|([^|]*)\|)?\s*([A-Za-z0-9_]+)"
    )
    edges = []
    for line in mermaid_code.splitlines():
        line_clean = line.strip()
        if line_clean.startswith("%%"):
            continue
        for m in edge_pattern.finditer(line_clean):
            src, arrow, label, dst = m.groups()
            if src.lower() not in ("classdef", "linkstyle") and dst.lower() not in ("classdef", "linkstyle"):
                edges.append({
                    "src": src,
                    "dst": dst,
                    "arrow": arrow,
                    "label": label if label else ""
                })
    return edges


def split_mermaid_subgraphs(mermaid_code: str, base_title: str = "Figure") -> Optional[List[Tuple[str, str]]]:
    """
    Splits a complex Mermaid flowchart with multiple top-level subgraphs into sequential figure panels.
    Injects connector stubs for inter-subgraph transitions.

    Returns a list of tuples: [(panel_title, mermaid_code), ...] or None if splitting is not applicable.
    """
    subgraphs = parse_subgraphs(mermaid_code)
    if len(subgraphs) < 2:
        return None

    preamble, styles = extract_preamble_and_styles(mermaid_code)
    edges = parse_all_edges(mermaid_code)

    # Build node-to-subgraph lookup map
    node_to_sg = {}
    for sg_idx, sg in enumerate(subgraphs):
        for n in sg["nodes"]:
            node_to_sg[n] = sg_idx

    # Categorize edges
    internal_edges: Dict[int, List[Dict]] = {i: [] for i in range(len(subgraphs))}
    cross_edges: List[Dict] = []

    for edge in edges:
        src_sg = node_to_sg.get(edge["src"])
        dst_sg = node_to_sg.get(edge["dst"])
        if src_sg is not None and dst_sg is not None:
            if src_sg == dst_sg:
                internal_edges[src_sg].append(edge)
            else:
                cross_edges.append({
                    "src": edge["src"],
                    "dst": edge["dst"],
                    "arrow": edge["arrow"],
                    "label": edge["label"],
                    "src_sg": src_sg,
                    "dst_sg": dst_sg
                })

    panels = []
    connector_style = "classDef connectorStub fill:#1a202c,stroke:#3182ce,stroke-width:1.5px,stroke-dasharray: 4 4,color:#e2e8f0,font-size:11px;"

    for idx, sg in enumerate(subgraphs):
        panel_label = f"{base_title} (Part {chr(65 + idx)}: {sg['title']})"
        panel_code_lines = [
            preamble,
            connector_style
        ]
        panel_code_lines.extend(styles)
        panel_code_lines.append("")

        # Add the subgraph body
        panel_code_lines.append(f'subgraph {sg["id"]} ["{sg["title"]}"]')
        for l in sg["lines"]:
            panel_code_lines.append(l)
        panel_code_lines.append("end")
        panel_code_lines.append("")

        # Add Inbound Connector Stubs (from earlier subgraphs)
        inbound = [e for e in cross_edges if e["dst_sg"] == idx]
        for e in inbound:
            src_sg_name = subgraphs[e["src_sg"]]["title"]
            stub_id = f"STUB_FROM_{e['src_sg']}_{e['src']}"
            lbl = f"|{e['label']}|" if e['label'] else ""
            panel_code_lines.append(
                f'{stub_id}["◀ From: {src_sg_name}"]:::connectorStub {e["arrow"]}{lbl} {e["dst"]}'
            )

        # Add Outbound Connector Stubs (to subsequent subgraphs)
        outbound = [e for e in cross_edges if e["src_sg"] == idx]
        for e in outbound:
            dst_sg_name = subgraphs[e["dst_sg"]]["title"]
            stub_id = f"STUB_TO_{e['dst_sg']}_{e['dst']}"
            lbl = f"|{e['label']}|" if e['label'] else ""
            panel_code_lines.append(
                f'{e["src"]} {e["arrow"]}{lbl} {stub_id}["▶ Continue to: {dst_sg_name}"]:::connectorStub'
            )

        panels.append((panel_label, "\n".join(panel_code_lines)))

    return panels


def should_split_diagram(width: int, height: int, threshold_ratio: float = 1.04) -> bool:
    """
    Evaluates whether a rendered diagram overflows 3/4 of a docx printable page height.
    At 6.5in printable width, 3/4 page height is ~6.75in. Ratio = 6.75 / 6.5 = 1.038 (~1.04).
    """
    if width <= 0 or height <= 0:
        return False
    aspect_ratio = float(height) / float(width)
    return aspect_ratio >= threshold_ratio
