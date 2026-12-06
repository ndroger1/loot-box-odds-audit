"""Build the peer-review draft (.docx) from the Markdown files in drafts/.

    python drafts/build_docx.py

Reads drafts/0*.md in name order and writes drafts/Nick_Rogers_Capstone_Full_Draft.docx.
Handles the Markdown used in these files: headings, paragraphs, bullet and
numbered lists, tables, images, **bold**, *italic*, `code` and --- page breaks.
Needs python-docx (pip install python-docx).
"""

from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT  # noqa: F401  (kept for later landscape tables)
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = HERE / "Nick_Rogers_Capstone_Full_Draft.docx"
INLINE = re.compile(r"(\*\*[^*]+\*\*|\*[^*\s][^*]*\*|`[^`]+`|\[[^\]]+\]\([^)]+\))")


def add_inline(par, text: str) -> None:
    for part in INLINE.split(text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            par.add_run(part[2:-2]).bold = True
        elif part.startswith("`") and part.endswith("`"):
            run = par.add_run(part[1:-1])
            run.font.name = "Consolas"
            run.font.size = Pt(9.5)
        elif part.startswith("[") and "](" in part:
            label, url = part[1:-1].split("](", 1)
            run = par.add_run(f"{label} ({url})" if not url.startswith("#") else label)
            run.font.color.rgb = RGBColor(0x1F, 0x4E, 0x99)
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            par.add_run(part[1:-1]).italic = True
        else:
            par.add_run(part)


def shade(cell, hex_fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_fill)
    tc_pr.append(shd)


def add_table(doc, lines: list[str]) -> None:
    rows = [[c.strip() for c in ln.strip().strip("|").split("|")] for ln in lines
            if not re.match(r"^\|?\s*:?-{2,}", ln.strip())]
    table = doc.add_table(rows=len(rows), cols=len(rows[0]))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, row in enumerate(rows):
        for j, text in enumerate(row[: len(rows[0])]):
            cell = table.cell(i, j)
            cell.paragraphs[0].text = ""
            add_inline(cell.paragraphs[0], text)
            for run in cell.paragraphs[0].runs:
                run.font.size = Pt(9)
                if i == 0:
                    run.bold = True
            if i == 0:
                shade(cell, "E8EEF7")
    doc.add_paragraph()


def build() -> Path:
    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(11)
    for section in doc.sections:
        section.left_margin = section.right_margin = Inches(1)
    files = sorted(HERE.glob("0*.md"))
    for k, path in enumerate(files):
        if k:
            doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
        lines = path.read_text(encoding="utf-8").splitlines()
        i = 0
        while i < len(lines):
            line = lines[i]
            s = line.strip()
            if not s:
                i += 1
                continue
            if s.startswith("```"):
                i += 1
                while i < len(lines) and not lines[i].strip().startswith("```"):
                    run = doc.add_paragraph().add_run(lines[i])
                    run.font.name = "Consolas"
                    run.font.size = Pt(9.5)
                    i += 1
                i += 1
                continue
            if s.startswith("|"):
                block = []
                while i < len(lines) and lines[i].strip().startswith("|"):
                    block.append(lines[i])
                    i += 1
                add_table(doc, block)
                continue
            if s == "---":
                doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
            elif m := re.match(r"^(#{1,4})\s+(.*)", s):
                level = len(m.group(1))
                h = doc.add_heading(level=min(level, 3) if level > 1 else 0 if k == 0 else 1)
                add_inline(h, m.group(2))
            elif m := re.match(r"^!\[(.*?)\]\((.*?)\)", s):
                img = (HERE / m.group(2)).resolve()
                if img.exists():
                    doc.add_picture(str(img), width=Inches(6.2))
                    cap = doc.add_paragraph()
                    add_inline(cap, m.group(1))
                    for run in cap.runs:
                        run.font.size = Pt(9)
                        run.italic = True
                else:
                    doc.add_paragraph(f"[Missing figure: {m.group(2)}]")
            elif m := re.match(r"^[-*]\s+(.*)", s):
                add_inline(doc.add_paragraph(style="List Bullet"), m.group(1))
            elif m := re.match(r"^\d+\.\s+(.*)", s):
                add_inline(doc.add_paragraph(style="List Number"), m.group(1))
            elif s.startswith(">"):
                par = doc.add_paragraph()
                add_inline(par, s.lstrip("> "))
                par.paragraph_format.left_indent = Inches(0.4)
            else:
                para = [s]
                while i + 1 < len(lines) and lines[i + 1].strip() and not re.match(
                        r"^(#|\||[-*]\s|\d+\.\s|!\[|>|---)", lines[i + 1].strip()):
                    i += 1
                    para.append(lines[i].strip())
                add_inline(doc.add_paragraph(), " ".join(para))
            i += 1
    doc.save(OUT)
    return OUT


if __name__ == "__main__":
    print(build())
