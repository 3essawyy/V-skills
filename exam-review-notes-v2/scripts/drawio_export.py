"""Export .drawio files to PNG, with LaTeX support (stdlib only).

Usage: python drawio_export.py <file.drawio or folder> [...]
Set DRAWIO to the draw.io executable if it is not found automatically.
"""
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path


def find_drawio():
    candidates = [
        os.environ.get("DRAWIO"),
        shutil.which("draw.io"),
        shutil.which("drawio"),
        os.path.expandvars(r"%LOCALAPPDATA%\Programs\draw.io\draw.io.exe"),
        r"C:\Program Files\draw.io\draw.io.exe",
        "/Applications/draw.io.app/Contents/MacOS/draw.io",
    ]
    return next((c for c in candidates if c and os.path.isfile(c)), None)


def prepare(path):
    """Turn math typesetting on when needed. Returns warnings."""
    text = path.read_bytes().decode("utf-8")
    if "<mxGraphModel" not in text:
        return [f"{path.name}: no <mxGraphModel> (compressed file?), math not checked"]
    notes = []
    unbraced = len(re.findall(r"\\\((?!\s*\{)", text))
    if unbraced:
        notes.append(f"{path.name}: {unbraced} inline formula(s) without inner braces; they may line-break at '='")
    if "\\(" in text or "$$" in text:
        def on(match):
            tag = re.sub(r'\smath="[^"]*"', "", match.group(0))
            return tag.replace("<mxGraphModel", '<mxGraphModel math="1"', 1)

        updated = re.sub(r"<mxGraphModel[^>]*>", on, text)
        if updated != text:
            path.write_bytes(updated.encode("utf-8"))
    return notes


def main(args):
    if not args:
        print(__doc__)
        return 2
    exe = find_drawio()
    if not exe:
        print("FAIL draw.io desktop not found; set DRAWIO to its path")
        return 1
    files = []
    for arg in map(Path, args):
        files += sorted(arg.glob("*.drawio")) if arg.is_dir() else [arg]
    if not files:
        print("FAIL no .drawio files found")
        return 1
    failed = 0
    for src in files:
        if not src.is_file():
            print(f"FAIL {src}: not found")
            failed += 1
            continue
        for note in prepare(src):
            print("WARN", note)
        png = src.with_suffix(".png")
        before = png.stat().st_mtime_ns if png.exists() else None
        subprocess.run([exe, "-x", "-f", "png", "-s", "2", "-b", "10", "-o", str(png), str(src)],
                       capture_output=True, timeout=120)
        if png.exists() and png.stat().st_mtime_ns != before:
            print("ok  ", png)
        else:
            print("FAIL", src, "was not exported")
            failed += 1
    print(f"{len(files) - failed}/{len(files)} exported. Now open each PNG and check it.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
