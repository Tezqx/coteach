"""Build PASSPORT.docx (and the Knowledge copy) from PASSPORT.md. Run: python chatgpt_edu/build_passport_docx.py"""
import re
from pathlib import Path
from docx import Document
from docx.shared import Pt

ROOT = Path(__file__).resolve().parent.parent
md = (ROOT / "PASSPORT.md").read_text(encoding="utf-8").splitlines()
doc = Document()
doc.styles["Normal"].font.name = "Calibri"
doc.styles["Normal"].font.size = Pt(11)


def add_runs(par, text):
    for part in re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)", text):
        if not part:
            continue
        if part.startswith("**"):
            par.add_run(part[2:-2]).bold = True
        elif part.startswith("`"):
            par.add_run(part[1:-1]).font.name = "Consolas"
        elif part.startswith("*") and len(part) > 2:
            par.add_run(part[1:-1]).italic = True
        else:
            par.add_run(part)


for line in md:
    s = line.rstrip()
    if not s.strip():
        continue
    if s.startswith("# "):
        doc.add_heading(s[2:], level=0)
    elif s.startswith("## "):
        doc.add_heading(s[3:], level=1)
    elif s.startswith("### "):
        doc.add_heading(s[4:], level=2)
    elif re.match(r"^\s*- ", s):
        level = (len(s) - len(s.lstrip())) // 2
        style = "List Bullet" if level == 0 else "List Bullet 2"
        add_runs(doc.add_paragraph(style=style), s.lstrip()[2:])
    elif re.match(r"^\d+\. ", s):
        add_runs(doc.add_paragraph(style="List Number"), s.split(". ", 1)[1])
    else:
        add_runs(doc.add_paragraph(), s)

for out in (ROOT / "PASSPORT.docx", ROOT / "chatgpt_edu" / "knowledge" / "CoTeach_passport.docx"):
    doc.save(out)
    print("saved", out)
