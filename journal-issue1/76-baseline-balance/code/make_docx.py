"""Plain Word copies of the Markdown files (headings, paragraphs, lists and tables)."""
import re
from pathlib import Path

import docx

ROOT = Path(__file__).resolve().parents[1]
for name in ("manuscript", "supplement"):
    d = docx.Document()
    lines = (ROOT / f"{name}.md").read_text(encoding="utf-8").split("\n")
    i = 0
    clean = lambda s: re.sub(r"\*\*(.+?)\*\*", r"\1", s).rstrip()
    while i < len(lines):
        s = lines[i]
        if s.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                if not re.fullmatch(r"\|[-| ]+\|", lines[i]):
                    rows.append([clean(c.strip()) for c in lines[i].strip("|").split("|")])
                i += 1
            t = d.add_table(rows=len(rows), cols=len(rows[0]))
            t.style = "Light Grid Accent 1"
            for r, row in enumerate(rows):
                for c, v in enumerate(row):
                    t.cell(r, c).text = v
            continue
        img = re.match(r"!\[(.*)\]\((.*)\)$", s)
        if img:
            d.add_picture(str(ROOT / img[2]), width=docx.shared.Inches(6))
            d.inline_shapes[-1]._inline.docPr.set("descr", img[1])
            i += 1
            continue
        m = re.match(r"(#+) (.*)", s)
        if m:
            d.add_heading(clean(m[2]), level=len(m[1]) - 1)
        elif s.startswith("- "):
            d.add_paragraph(clean(s[2:]), style="List Bullet")
        elif s.strip():
            d.add_paragraph(clean(s))
        i += 1
    d.save(ROOT / f"{name}.docx")
    print(name, "ok")
