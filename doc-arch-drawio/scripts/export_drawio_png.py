#!/usr/bin/env python3
"""
doc-arch-drawio: Headless Draw.io XML to High-Resolution PNG Exporter.
Uses Windows-native Edge/Chrome headless with bundled offline diagrams.net viewer engine.
"""

import sys
import os
import re
import json
import socketserver
import http.server
import threading
import subprocess
import tempfile
import argparse

def find_browser():
    candidates = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        "msedge",
        "chrome"
    ]
    for c in candidates:
        if os.path.isabs(c) and os.path.exists(c):
            return c
    return candidates[0]

class ReusableTCPServer(socketserver.TCPServer):
    allow_reuse_address = True

def export_png(drawio_path, output_png_path=None, scale=1.0, quality_dpi=300):
    if not os.path.exists(drawio_path):
        raise FileNotFoundError(f"Input file not found: {drawio_path}")
    
    if output_png_path is None:
        base, _ = os.path.splitext(drawio_path)
        output_png_path = base + ".png"
    
    output_png_path = os.path.abspath(output_png_path)
    os.makedirs(os.path.dirname(output_png_path), exist_ok=True)
    
    with open(drawio_path, "r", encoding="utf-8") as f:
        full_xml = f.read()
    
    # Extract mxGraphModel
    match = re.search(r'(<mxGraphModel[\s\S]*</mxGraphModel>)', full_xml)
    model_xml = match.group(1) if match else full_xml
    
    # Dimensions
    pw_match = re.search(r'pageWidth="(\d+)"', model_xml)
    ph_match = re.search(r'pageHeight="(\d+)"', model_xml)
    page_width = int(pw_match.group(1)) if pw_match else 1600
    page_height = int(ph_match.group(1)) if ph_match else 920
    
    # Background
    bg_match = re.search(r'background="([^"]+)"', model_xml)
    bg_color = bg_match.group(1) if bg_match else "#0B1329"
    
    # Locate viewer-static.min.js
    script_dir = os.path.dirname(os.path.abspath(__file__))
    viewer_src = os.path.join(script_dir, "viewer-static.min.js")
    if not os.path.exists(viewer_src):
        raise FileNotFoundError(f"Missing viewer engine: {viewer_src}")
    
    # Setup temporary staging directory for HTTP serving
    with tempfile.TemporaryDirectory() as tmpdir:
        # Copy viewer script into tmpdir
        tmp_viewer = os.path.join(tmpdir, "viewer-static.min.js")
        with open(viewer_src, "rb") as src_f, open(tmp_viewer, "wb") as dst_f:
            dst_f.write(src_f.read())
        
        scaled_width = int(page_width * scale)
        scaled_height = int(page_height * scale)
        
        html_content = f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <style>
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      padding: 0;
      background: {bg_color};
      width: {page_width}px;
      height: {page_height}px;
      overflow: hidden;
    }}
    #graph-container {{
      width: {page_width}px;
      height: {page_height}px;
      background: {bg_color};
    }}
  </style>
  <script src="viewer-static.min.js"></script>
</head>
<body>
  <div id="graph-container"></div>
  <script>
    var xmlStr = {json.dumps(model_xml)};
    var el = document.getElementById('graph-container');
    try {{
      var doc = mxUtils.parseXml(xmlStr);
      var viewer = new GraphViewer(el, doc.documentElement, {{
        'auto-fit': false,
        'resize': false,
        'border': 0,
        'zoom': {scale}
      }});
      document.body.setAttribute('data-rendered', 'true');
    }} catch(e) {{
      console.error(e);
      document.body.setAttribute('data-rendered', 'error');
    }}
  </script>
</body>
</html>
"""
        html_file = os.path.join(tmpdir, "index.html")
        with open(html_file, "w", encoding="utf-8") as f:
            f.write(html_content)
        
        # Start ephemeral HTTP server on random free port
        class SilentHandler(http.server.SimpleHTTPRequestHandler):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, directory=tmpdir, **kwargs)
            def log_message(self, format, *args):
                pass
        
        httpd = ReusableTCPServer(("127.0.0.1", 0), SilentHandler)
        port = httpd.server_address[1]
        server_thread = threading.Thread(target=httpd.serve_forever, daemon=True)
        server_thread.start()
        
        browser = find_browser()
        cmd = [
            browser,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--virtual-time-budget=3000",
            f"--window-size={scaled_width},{scaled_height}",
            f"--screenshot={output_png_path}",
            f"http://127.0.0.1:{port}/index.html"
        ]
        
        res = subprocess.run(cmd, capture_output=True, encoding="utf-8", errors="ignore")
        httpd.shutdown()
        
        if res.returncode != 0:
            raise RuntimeError(f"Browser export failed (code {res.returncode}): {res.stderr}")
        
        if not os.path.exists(output_png_path) or os.path.getsize(output_png_path) == 0:
            raise RuntimeError("Export failed: Output PNG file was not generated.")
        
        return output_png_path

def main():
    parser = argparse.ArgumentParser(description="Headless Draw.io XML to High-Resolution PNG Exporter")
    parser.add_argument("drawio_file", help="Path to input .drawio file")
    parser.add_argument("output_png", nargs="?", default=None, help="Path to output .png file (optional)")
    parser.add_argument("--scale", type=float, default=1.0, help="Scale factor (default: 1.0)")
    args = parser.parse_args()
    
    out = export_png(args.drawio_file, args.output_png, scale=args.scale)
    print(f"Exported: {out} ({os.path.getsize(out)} bytes)")

if __name__ == "__main__":
    main()
