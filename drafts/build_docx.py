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
from docx.shared import Inches, Pt

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = HERE / "Nick_Rogers_Capstone_Full_Draft.docx"
INLINE = re.compile(r"(\*\*[^*]+\*\*|\*[^*\s][^*]*\*|`[^`]+`|\[[^\]]+\]\([^)]+\))")


FONT = "Times New Roman"
_THEME_ATTRS = ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme")


def black_times(doc) -> None:
    """Make every piece of text black Times New Roman: document defaults,
    every style and every run (body, tables, headers and footers)."""
    from docx.oxml import parse_xml
    from docx.oxml.ns import nsdecls

    def fix(rpr) -> None:
        fonts = rpr.get_or_add_rFonts()
        for a in _THEME_ATTRS:
            fonts.attrib.pop(qn(a), None)
        for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
            fonts.set(qn(a), FONT)
        color = rpr.get_or_add_color()
        for a in ("w:themeColor", "w:themeShade", "w:themeTint"):
            color.attrib.pop(qn(a), None)
        color.set(qn("w:val"), "000000")

    styles = doc.styles.element
    defaults = styles.find(qn("w:docDefaults"))
    if defaults is None:
        defaults = parse_xml(f"<w:docDefaults {nsdecls('w')}/>")
        styles.insert(0, defaults)
    rpr_default = defaults.find(qn("w:rPrDefault"))
    if rpr_default is None:
        rpr_default = parse_xml(f"<w:rPrDefault {nsdecls('w')}><w:rPr/></w:rPrDefault>")
        defaults.insert(0, rpr_default)
    # Rebuild the default run properties as a typed element so the helper methods exist.
    old = rpr_default.find(qn("w:rPr"))
    new = parse_xml(f"<w:rPr {nsdecls('w')}/>")
    if old is not None:
        for child in list(old):
            new.append(child)
        rpr_default.remove(old)
    rpr_default.append(new)
    fix(new)
    for style in doc.styles:
        if style.type in (1, 2, 3):  # paragraph, character, table styles
            fix(style.element.get_or_add_rPr())
    for rpr in styles.iter(qn("w:rPr")):  # includes table styles' conditional formats
        fix(rpr)
    parts = [doc.element.body]
    for section in doc.sections:
        for hf in (section.header, section.footer, section.first_page_header,
                   section.first_page_footer, section.even_page_header, section.even_page_footer):
            parts.append(hf._element)
    for part in parts:
        for r in part.iter(qn("w:r")):
            fix(r.get_or_add_rPr())


def add_inline(par, text: str) -> None:
    for part in INLINE.split(text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            par.add_run(part[2:-2]).bold = True
        elif part.startswith("`") and part.endswith("`"):
            run = par.add_run(part[1:-1])
            run.font.size = Pt(9.5)
        elif part.startswith("[") and "](" in part:
            label, url = part[1:-1].split("](", 1)
            run = par.add_run(f"{label} ({url})" if not url.startswith("#") else label)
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
    style.font.name = FONT
    style.font.size = Pt(11)
    for section in doc.sections:
        section.left_margin = section.right_margin = Inches(1)
    files = sorted(HERE.glob("0*.md"))
    in_refs = False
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
                in_refs = m.group(2).strip().lower() == "references"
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
                par = doc.add_paragraph()
                add_inline(par, " ".join(para))
                if in_refs:  # APA hanging indent
                    par.paragraph_format.left_indent = Inches(0.5)
                    par.paragraph_format.first_line_indent = Inches(-0.5)
            i += 1
    black_times(doc)
    doc.save(OUT)
    return OUT


if __name__ == "__main__":
    print(build())
