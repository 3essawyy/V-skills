#!/usr/bin/env python3
"""
doc-arch-drawio helper: Programmatic generator template for anti-soup Draw.io architecture diagrams.
Supports both Clean Enterprise Light (eye-friendly default) and Executive Navy (dark) palettes.
"""

THEMES = {
    "light": {
        "canvas": "#F8FAFC",
        "header_fill": "#FFFFFF",
        "header_stroke": "#0284C7",
        "header_title": "#0F172A",
        "header_subtitle": "#475569",
        "lane_fill": "#F1F5F9",
        "lane_stroke": "#CBD5E1",
        "lane_header": "#0369A1",
        "card_fill": "#FFFFFF",
        "card_stroke": "#0284C7",
        "card_title": "#0F172A",
        "card_subtitle": "#475569",
        "card_tag": "#0369A1",
        "connector_data": "#0284C7",
        "connector_success": "#059669",
        "connector_alert": "#D97706",
        "label_bg": "#FFFFFF",
        "label_text": "#1E293B",
    },
    "dark": {
        "canvas": "#0B1329",
        "header_fill": "#0B1329",
        "header_stroke": "#38BDF8",
        "header_title": "#38BDF8",
        "header_subtitle": "#94A3B8",
        "lane_fill": "#0E1A30",
        "lane_stroke": "#1E293B",
        "lane_header": "#38BDF8",
        "card_fill": "#162847",
        "card_stroke": "#0284C7",
        "card_title": "#F8FAFC",
        "card_subtitle": "#94A3B8",
        "card_tag": "#38BDF8",
        "connector_data": "#38BDF8",
        "connector_success": "#10B981",
        "connector_alert": "#F59E0B",
        "label_bg": "#0B1329",
        "label_text": "#94A3B8",
    }
}

def generate_base_drawio(title="System Architecture", subtitle="Enterprise Architecture", width=1600, height=920, theme="light"):
    t = THEMES.get(theme, THEMES["light"])
    xml_header = f"""<mxfile host="app.diagrams.net" agent="doc-arch-drawio">
  <diagram name="{title}" id="arch-001">
    <mxGraphModel dx="1400" dy="800" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{width}" pageHeight="{height}" background="{t['canvas']}">
      <root>
        <mxCell id="0" />
        <mxCell id="1" parent="0" />
        <!-- Master Header -->
        <mxCell id="header" parent="1" style="whiteSpace=wrap;rounded=1;fillColor={t['header_fill']};strokeColor={t['header_stroke']};strokeWidth=2;html=1;fontFamily=Segoe UI, Inter, sans-serif;fontStyle=1;align=center;verticalAlign=middle;" value="&lt;b&gt;&lt;font style=&#39;font-size: 19px; color: {t['header_title']};&#39;&gt;{title.upper()}&lt;/font&gt;&lt;/b&gt;&lt;br/&gt;&lt;font style=&#39;font-size: 11px; color: {t['header_subtitle']};&#39;&gt;{subtitle}&lt;/font&gt;" vertex="1">
          <mxGeometry x="40" y="25" width="{width - 80}" height="65" as="geometry" />
        </mxCell>
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>"""
    return xml_header

if __name__ == "__main__":
    print(generate_base_drawio())
