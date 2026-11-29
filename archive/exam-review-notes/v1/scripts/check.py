"""Budget + structure checker for exam-review-notes outputs (stdlib only).

Usage (run with: python -I -X utf8 check.py ...):
  check.py "<Exam> Review.notes.md" [--outline outline.md] [--ledger ledger.md] [--no-past]
  check.py "<Exam> Past Exams.notes.md" [--ledger ledger.md]
  check.py --ledger ledger.md                  (ledger only)
  check.py --outline outline.md                (outline quota sum only)
Exit code 1 when any FAIL is reported. WARN lines don't fail the build.
"""
import argparse
import difflib
import re
import sys
from pathlib import Path

QUOTA = {  # priority -> (max lines, max drills, max worked examples, max why-Qs)
    "highest": (650, 6, 4, 5),
    "high": (450, 4, 3, 4),
    "medium": (300, 3, 2, 3),
    "skim": (150, 2, 1, 2),
}
FRONT_MAX, FORMULA_MAX, FULL_CAP, SINGLE_CAP, MOCK_MAX = 60, 150, 4000, 800, 350
STOP = set("a an the of to and or for with in on by from is are as at -> → vs".split())

fails, warns = [], []


def fail(msg):
    fails.append(msg)


def warn(msg):
    warns.append(msg)


def cells_of(line):
    """Split a markdown table row on unescaped pipes."""
    return [c.strip() for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]


def norm_priority(text):
    t = re.sub(r"[*_`]", "", text).strip().lower()
    return t if t in QUOTA else None


# ---------------------------------------------------------------- structure
def check_details(lines, label):
    opens = sum(len(re.findall(r"<details\b", l)) for l in lines)
    closes = sum(l.count("</details>") for l in lines)
    if opens != closes:
        fail(f"{label}: unbalanced <details> ({opens} open vs {closes} close)")
    for i, l in enumerate(lines[:-1]):
        if "</summary>" in l and lines[i + 1].strip() != "":
            warn(f"{label}: line {i + 2}: no blank line after </summary> (markdown won't render)")


def check_tables(lines, label):
    """Raw | inside `code` or $math$ in a table row splits the cell."""
    in_fence = False
    header_cols = None
    for i, l in enumerate(lines, 1):
        if l.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence or not l.lstrip().startswith("|"):
            header_cols = None
            continue
        body = l.replace("\\|", "")
        spans = re.findall(r"`[^`]*`", body) + re.findall(r"\$[^$]+\$", body)
        if any("|" in s for s in spans):
            fail(f"{label}: line {i}: raw | inside `code`/$math$ in a table row (escape as \\|)")
        n = len(cells_of(l))
        if header_cols is None:
            header_cols = n
        elif not re.fullmatch(r"\|?[\s:|-]+\|?", l.strip()) and n != header_cols:
            warn(f"{label}: line {i}: table row has {n} cells, header has {header_cols}")


def check_line_endings(path, label):
    raw = Path(path).read_bytes()
    n = raw.count(b"\r\n")
    if n:
        fail(f"{label}: {n} CRLF line endings; save as LF (CRLF breaks Mermaid in VS Code)")


def check_mermaid(lines, label):
    """Renderer-safe subset: VS Code's preview is stricter than mmdc."""
    blocks, cur, start = [], None, 0
    for i, l in enumerate(lines, 1):
        if l.strip().startswith("```mermaid"):
            cur, start = [], i
        elif cur is not None and l.strip().startswith("```"):
            blocks.append((start, cur))
            cur = None
        elif cur is not None:
            cur.append((i, l))
    ids_seen = {}
    for start, body in blocks:
        for i, l in body:
            if l.strip().startswith(("%%", "classDef")):
                continue
            if re.search(r"[^\x00-\x7f]", l):
                fail(f"{label}: line {i}: non-ASCII in Mermaid label (use eps, alpha, ->)")
            for lab in re.findall(r'[\[\(\{]"([^"]*)"[\]\)\}]', l):  # node labels only
                if "|" in lab:
                    fail(f"{label}: line {i}: '|' inside Mermaid node label (use 'or' or a comma)")
                if "[" in lab or "]" in lab:
                    warn(f"{label}: line {i}: [ ] inside Mermaid label (use ( ))")
                for part in lab.split("<br/>"):
                    if re.match(r"\s*(\d+\.\s|[-+*#>]\s?)", part):
                        fail(f"{label}: line {i}: Mermaid label line '{part[:20]}' starts like Markdown")
            for nid in re.findall(r"(?:^\s+|-->\s*|-\.->\s*|\|\s*)([A-Za-z]\w*)(?=[\[\(\{:])", l):
                if nid in ids_seen and ids_seen[nid] != start:
                    warn(f"{label}: line {i}: Mermaid node id '{nid}' reused from the diagram at line "
                         f"{ids_seen[nid]}; prefix ids per diagram")
                ids_seen.setdefault(nid, start)


def split_chapters(lines):
    heads = [(i, m) for i, l in enumerate(lines)
             if (m := re.match(r"^## Chapter (\w+)\s*[—-]\s*(.+)", l))]
    if not heads:
        return lines, []
    front_end = heads[0][0]
    while front_end > 0 and (lines[front_end - 1].strip() in ("", "---")
                             or lines[front_end - 1].startswith("<a id=")):
        front_end -= 1
    chapters = []
    for k, (i, m) in enumerate(heads):
        end = heads[k + 1][0] if k + 1 < len(heads) else len(lines)
        chapters.append((m.group(1), m.group(2).strip(), lines[i:end]))
    return lines[:front_end], chapters


# ---------------------------------------------------------------- outline
def read_plan(path):
    """Chapter plan rows -> {ch: (priority, max_lines, max_drills, title)}."""
    plan = {}
    for l in Path(path).read_text(encoding="utf-8").splitlines():
        c = cells_of(l)
        if len(c) >= 6 and re.fullmatch(r"\w+", c[0]) and c[0].lower() != "ch":
            try:
                max_lines, max_drills = int(c[4]), int(c[5])
            except ValueError:
                continue
            if not c[0].isdigit():
                warn(f"outline: chapter '{c[0]}' is not a number; review chapters are numbered")
            plan[c[0]] = (norm_priority(c[3]), max_lines, max_drills, c[1])
    return plan


def check_outline(plan, single):
    if not plan:
        warn("outline: no chapter-plan rows parsed")
        return
    total = FRONT_MAX + sum(v[1] for v in plan.values())
    cap = SINGLE_CAP if single else FULL_CAP
    print(f"Outline quota sum: {FRONT_MAX} front + {total - FRONT_MAX} = {total} / {cap}")
    if not single and total > cap:
        fail(f"outline: quota sum {total} > {cap}; demote chapters")
    for ch, (pr, ml, md, title) in plan.items():
        if pr and (ml > QUOTA[pr][0] or md > QUOTA[pr][1]):
            fail(f"outline: ch{ch} quota {ml}/{md} exceeds {pr} limits {QUOTA[pr][0]}/{QUOTA[pr][1]}")
    n_ch = sum(1 for v in plan.values() if v[0])
    n_hi = sum(1 for v in plan.values() if v[0] == "highest")
    if n_ch >= 3 and n_hi / n_ch > 0.4:
        warn(f"outline: {n_hi}/{n_ch} chapters are Highest (> 40%); priorities stop ranking")


def plan_from_toc(lines):
    out = {}
    for l in lines:
        m = re.match(r"^\|\s*\[(\w+)\]\(#ch\w+\)\s*\|[^|]*\|([^|]*)\|", l)
        if m and norm_priority(m.group(2)):
            pr = norm_priority(m.group(2))
            out[m.group(1)] = (pr, QUOTA[pr][0], QUOTA[pr][1], "")
    return out


# ---------------------------------------------------------------- review
def section(lines, name):
    start = next((i for i, l in enumerate(lines) if re.match(rf"^###\s+(\S+\s+)?{name}", l, re.I)), None)
    if start is None:
        return []
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("### ")), len(lines))
    return lines[start:end]


def check_drills(ch, lines, no_past):
    drills = [i for i, l in enumerate(lines) if re.match(r"^####\s+P\w*\.\d+", l)]
    predicted = 0
    for i in drills:
        nxt = next((lines[j] for j in range(i + 1, min(i + 4, len(lines))) if lines[j].strip()), "")
        tag_line = lines[i] + " " + nxt
        if "redicted format" in tag_line:
            predicted += 1
        elif "mirrors" not in tag_line.lower():
            warn(f"ch{ch}: drill '{lines[i][5:60]}' has no 'mirrors ...' / 'Predicted format' line")
    if drills and not no_past and predicted / len(drills) > 0.2:
        warn(f"ch{ch}: {predicted}/{len(drills)} drills are Predicted format (> 20%)")
    return len(drills)


def check_toc(lines, chapters):
    toc = {m.group(1) for l in lines if (m := re.match(r"^\|\s*\[(\w+)\]\(#ch\w+\)", l))}
    real = {num for num, _, _ in chapters}
    if toc and toc != real:
        fail(f"TOC/chapter mismatch: TOC only {sorted(toc - real)}, chapters only {sorted(real - toc)}")
    anchors = {m.group(1) for l in lines if (m := re.match(r'^<a id="ch(\w+)"', l))}
    missing = real - anchors
    if missing:
        fail(f"chapters without <a id=\"chN\"> anchor: {sorted(missing)}")


def check_review(path, lines, plan, no_past):
    single = bool(re.search(r" - Ch\w+ ", path.name))
    total = len(lines)
    front, chapters = split_chapters(lines)
    if not chapters:
        fail("no '## Chapter N — Title' headings found")
    if not single and len(front) > FRONT_MAX:
        fail(f"front matter {len(front)} lines > {FRONT_MAX}")
    if not single:
        check_toc(lines, chapters)
    plan = plan or plan_from_toc(lines)

    print(f"{'Ch':<4}{'Lines':>7}{'Max':>6}{'Drills':>8}{'Max':>5}{'WEx':>5}{'Why':>5}  Priority  Title")
    for num, title, ch_lines in chapters:
        n = len(ch_lines)
        drills = check_drills(num, ch_lines, no_past)
        wex = sum(1 for l in section(ch_lines, "Worked examples") if l.startswith("#### "))
        why = sum(1 for l in ch_lines if re.match(r"^\*\*W\w*\.\d+\*\*", l))
        pr, max_l, max_d, _ = plan.get(num, (None, None, None, ""))
        if "formula" in title.lower():
            max_l, max_d = max_l or FORMULA_MAX, 0
        if max_l is None:
            warn(f"ch{num}: no priority/quota found (outline or TOC); skipping quota checks")
        else:
            if single and pr:
                max_d += 2
            if n > max_l and not single:
                fail(f"ch{num}: {n} lines > {max_l}")
            if drills > max_d:
                fail(f"ch{num}: {drills} drills > {max_d}")
            if pr:
                _, _, max_w, max_y = QUOTA[pr]
                if wex > max_w:
                    fail(f"ch{num}: {wex} worked examples > {max_w}")
                if why > max_y:
                    fail(f"ch{num}: {why} why-Qs > {max_y}")
        print(f"{num:<4}{n:>7}{(max_l or '-'):>6}{drills:>8}{(max_d if max_d is not None else '-'):>5}"
              f"{wex:>5}{why:>5}  {(pr or '-'):<9} {title[:40]}")
        check_details(ch_lines, f"ch{num}")

    check_tables(lines, "review")
    cap = SINGLE_CAP if single else FULL_CAP
    print(f"TOTAL {total} / {cap}  (front {len(front)})")
    if total > cap:
        fail(f"total {total} lines > {cap}")


def check_companion(lines):
    check_details(lines, "companion")
    check_tables(lines, "companion")
    mock = next((i for i, l in enumerate(lines) if re.match(r'^<a id="mock"', l) or re.match(r"^## Mock", l)), None)
    if mock is None:
        warn("companion: no mock section found")
        return
    end = next((i for i in range(mock + 2, len(lines)) if re.match(r"^## (?!#)", lines[i])
                and not lines[i].startswith("## Mock")), len(lines))
    n = end - mock
    print(f"Mock: {n} / {MOCK_MAX} lines   Total file: {len(lines)} (past exams uncapped)")
    if n > MOCK_MAX:
        fail(f"mock {n} lines > {MOCK_MAX}")


# ---------------------------------------------------------------- ledger
def tokens(s):
    return {w for w in re.findall(r"[a-z0-9()'+*]+", s.lower()) if w not in STOP}


def check_ledger(path):
    rows = []
    for l in Path(path).read_text(encoding="utf-8").splitlines():
        if not l.lstrip().startswith("|"):
            continue
        c = cells_of(l)
        if c[0] in ("ID", "") or set(c[0]) <= set("-: "):
            continue
        if len(c) != 5:
            fail(f"ledger: row '{c[0]}' has {len(c)} cells, expected 5 (raw | in a cell? use 'or' or \\|)")
            continue
        rows.append(c)
    seen = []
    for c in rows:
        iid, skill, variant = c[0], c[2].lower(), c[4].strip("— -")
        tk = tokens(skill)
        for oid, oskill, otk in seen:
            if variant:
                break
            r = difflib.SequenceMatcher(None, skill, oskill).ratio()
            j = len(tk & otk) / len(tk | otk) if tk | otk else 0
            if r > 0.85:
                fail(f"ledger: {iid} repeats {oid} (text {r:.2f}) and is not marked as a variant")
            elif j >= 0.6:
                warn(f"ledger: {iid} overlaps {oid} (word overlap {j:.2f}); reworded repeat? mark Variant of")
        seen.append((iid, skill, tk))
    print(f"Ledger: {len(rows)} items checked")


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file", nargs="?")
    ap.add_argument("--outline")
    ap.add_argument("--ledger")
    ap.add_argument("--no-past", action="store_true", help="no past exams exist: skip the 20%% rule")
    a = ap.parse_args()
    if not (a.file or a.outline or a.ledger):
        ap.error("give a file, --outline or --ledger")

    path = Path(a.file) if a.file else None
    single = bool(path and re.search(r" - Ch\w+ ", path.name))
    plan = read_plan(a.outline) if a.outline else {}
    if a.outline:
        check_outline(plan, single)
    if path:
        lines = path.read_text(encoding="utf-8").splitlines()
        check_line_endings(path, path.name)
        check_mermaid(lines, path.name)
        if "Past Exams" in path.name:
            check_companion(lines)
        else:
            check_review(path, lines, plan, a.no_past)
    if a.ledger:
        check_ledger(a.ledger)
    for w in warns:
        print("WARN", w)
    for f in fails:
        print("FAIL", f)
    print("RESULT:", "FAIL" if fails else "PASS")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
