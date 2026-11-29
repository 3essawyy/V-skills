"""Write the '(answers inline)' variant: unwrap every <details> block (stdlib only).

Usage: python inline.py "<Exam> Review.notes.md"   ->   "<Exam> Review (answers inline).notes.md"
"""
import re
import sys
from pathlib import Path

src = Path(sys.argv[1])
name = src.name
if name.endswith(".notes.md"):
    out_name = name[: -len(".notes.md")] + " (answers inline).notes.md"
else:
    out_name = src.stem + " (answers inline)" + src.suffix
out = src.with_name(out_name)

text = src.read_text(encoding="utf-8").replace("\r\n", "\n")
# <details ...><summary><b>X</b></summary>  (same line or split)  ->  **X**
text = re.sub(r"<details[^>]*>\s*<summary>\s*(?:<b>)?(.*?)(?:</b>)?\s*</summary>", r"**\1**", text, flags=re.S)
text = re.sub(r"^[ \t]*</details>[ \t]*\n?", "", text, flags=re.M)
text = re.sub(r"<details[^>]*>", "", text)  # any details without summary
text = re.sub(r"\n{3,}", "\n\n", text)
with open(out, "w", encoding="utf-8", newline="\n") as fh:  # LF: CRLF breaks Mermaid in VS Code
    fh.write(text)
print(f"wrote {out}")
