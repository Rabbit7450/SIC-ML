#!/usr/bin/env python3
"""Maqueta documento_fuente.md como DOCX; el índice se completa en dos pasadas."""
from __future__ import annotations

import json
import re
import sys
import unicodedata
from dataclasses import dataclass
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor
from PIL import Image

BASE = Path(__file__).resolve().parent
SOURCE = BASE / "documento_fuente.md"
NAVY = "17324D"; BLUE = "2E6F9E"; PALE = "EAF1F5"; GRAY = "5C6670"


@dataclass
class Entry:
    kind: str
    level: int
    title: str
    key: str


def norm(text: str) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"\s+", " ", text).strip().lower()


def shade(cell, color: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd")) or OxmlElement("w:shd")
    shd.set(qn("w:fill"), color); tc_pr.append(shd)


def set_cell_margins(cell, top=60, start=80, bottom=60, end=80) -> None:
    tc = cell._tc; tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar"); tc_pr.append(tc_mar)
    for m, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{m}")) or OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(value)); node.set(qn("w:type"), "dxa"); tc_mar.append(node)


def add_page_number(paragraph) -> None:
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run("Página ")
    run.font.name = "Liberation Sans"; run.font.size = Pt(9)
    fld = OxmlElement("w:fldSimple"); fld.set(qn("w:instr"), "PAGE")
    paragraph._p.append(fld)


def set_repeat_table_header(row) -> None:
    tr_pr = row._tr.get_or_add_trPr(); rep = OxmlElement("w:tblHeader")
    rep.set(qn("w:val"), "true"); tr_pr.append(rep)


def prevent_row_split(row) -> None:
    tr_pr = row._tr.get_or_add_trPr(); tr_pr.append(OxmlElement("w:cantSplit"))


def parse_source() -> tuple[list[dict], list[Entry]]:
    lines = SOURCE.read_text(encoding="utf-8").splitlines()
    blocks: list[dict] = []; entries: list[Entry] = []
    fig_no = table_no = 0; i = 0
    while i < len(lines):
        raw = lines[i]; line = raw.strip()
        if not line: i += 1; continue
        if line == "[SALTO]": blocks.append({"type": "break"}); i += 1; continue
        if line.startswith("```"):
            code = []; i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code.append(lines[i]); i += 1
            i += 1; blocks.append({"type": "code", "text": "\n".join(code)}); continue
        m = re.match(r"^(#{1,5})\s+(.+)$", line)
        if m:
            level = len(m.group(1)); title = m.group(2).strip()
            blocks.append({"type": "heading", "level": level, "text": title})
            entries.append(Entry("heading", level, title, f"h{len(entries)}")); i += 1; continue
        m = re.match(r"^!\[(.+)\]\((.+)\)$", line)
        if m:
            fig_no += 1; title = m.group(1).strip()
            blocks.append({"type": "figure", "title": title, "path": m.group(2), "number": fig_no})
            entries.append(Entry("figure", 1, title, f"f{fig_no}")); i += 1; continue
        if line.startswith("Tabla:"):
            title = line.split(":", 1)[1].strip(); table_no += 1
            i += 1
            while i < len(lines) and not lines[i].strip(): i += 1
            table_lines = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                table_lines.append(lines[i].strip()); i += 1
            rows = [[c.strip() for c in r.strip("|").split("|")] for r in table_lines]
            rows = [r for n, r in enumerate(rows) if n != 1 or not all(re.fullmatch(r":?-{3,}:?", c.replace(" ", "")) for c in r)]
            blocks.append({"type": "table", "title": title, "rows": rows, "number": table_no})
            entries.append(Entry("table", 1, title, f"t{table_no}")); continue
        if line.startswith(">"):
            blocks.append({"type": "note", "text": line.lstrip("> ")}); i += 1; continue
        if re.match(r"^[-*]\s+", line):
            items = []
            while i < len(lines) and re.match(r"^[-*]\s+", lines[i].strip()):
                items.append(re.sub(r"^[-*]\s+", "", lines[i].strip())); i += 1
            blocks.append({"type": "bullets", "items": items}); continue
        para = [line]; i += 1
        while i < len(lines) and lines[i].strip() and not re.match(r"^(#|!\[|Tabla:|\[SALTO\]|```|>|[-*]\s+|\|)", lines[i].strip()):
            para.append(lines[i].strip()); i += 1
        blocks.append({"type": "paragraph", "text": " ".join(para)})
    return blocks, entries


def add_rich(paragraph, text: str, font_size: float | None = None) -> None:
    token = re.compile(r"(\*\*.+?\*\*|`.+?`|(?<!\*)\*[^*]+?\*(?!\*))")
    pos = 0
    for m in token.finditer(text):
        if m.start() > pos: paragraph.add_run(text[pos:m.start()])
        value = m.group(0); run = paragraph.add_run(value.strip("*`"))
        if value.startswith("**"): run.bold = True
        elif value.startswith("`"):
            run.font.name = "Liberation Mono"; run.font.size = Pt(font_size or 9)
            run.font.color.rgb = RGBColor.from_string(NAVY)
        else: run.italic = True
        pos = m.end()
    if pos < len(text): paragraph.add_run(text[pos:])
    for run in paragraph.runs:
        if font_size and run.font.name != "Liberation Mono": run.font.size = Pt(font_size)


def setup_document() -> Document:
    doc = Document(); section = doc.sections[0]
    section.page_width = Cm(21.59); section.page_height = Cm(27.94)
    section.top_margin = Cm(2.5); section.bottom_margin = Cm(2.4)
    section.left_margin = Cm(3.0); section.right_margin = Cm(2.5)
    section.header_distance = Cm(1.1); section.footer_distance = Cm(1.1)
    normal = doc.styles["Normal"]
    normal.font.name = "Liberation Serif"; normal.font.size = Pt(12)
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    normal.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    normal.paragraph_format.first_line_indent = Cm(1.25); normal.paragraph_format.space_after = Pt(6)
    for level in range(1, 6):
        style = doc.styles[f"Heading {level}"]
        style.font.name = "Liberation Sans"; style.font.color.rgb = RGBColor.from_string(NAVY)
        style.font.bold = True; style.font.size = Pt({1: 19, 2: 16, 3: 14, 4: 12.5, 5: 12}[level])
        style.paragraph_format.first_line_indent = Cm(0)
        style.paragraph_format.space_before = Pt(16 if level < 3 else 12)
        style.paragraph_format.space_after = Pt(10 if level < 3 else 7)
        style.paragraph_format.keep_with_next = True; style.paragraph_format.line_spacing = 1.05
    for name in ("CaptionCustom", "SourceCustom", "IndexEntry", "CodeCustom", "NoteCustom"):
        if name not in doc.styles: doc.styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
    cap = doc.styles["CaptionCustom"]; cap.font.name = "Liberation Sans"; cap.font.size = Pt(10); cap.font.bold = True
    cap.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER; cap.paragraph_format.first_line_indent = Cm(0)
    cap.paragraph_format.space_before = Pt(4); cap.paragraph_format.space_after = Pt(2); cap.paragraph_format.keep_with_next = True
    src = doc.styles["SourceCustom"]; src.font.name = "Liberation Serif"; src.font.size = Pt(9); src.font.italic = True
    src.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER; src.paragraph_format.first_line_indent = Cm(0); src.paragraph_format.space_after = Pt(8)
    idx = doc.styles["IndexEntry"]; idx.font.name = "Liberation Serif"; idx.font.size = Pt(10)
    idx.paragraph_format.first_line_indent = Cm(0); idx.paragraph_format.space_after = Pt(2); idx.paragraph_format.line_spacing = 1.0
    code = doc.styles["CodeCustom"]; code.font.name = "Liberation Mono"; code.font.size = Pt(8.5)
    code.paragraph_format.first_line_indent = Cm(0); code.paragraph_format.line_spacing = 1.0
    code.paragraph_format.left_indent = Cm(.5); code.paragraph_format.space_after = Pt(8)
    note = doc.styles["NoteCustom"]; note.font.name = "Liberation Serif"; note.font.size = Pt(10.5); note.font.italic = True
    note.paragraph_format.left_indent = Cm(.7); note.paragraph_format.right_indent = Cm(.7)
    note.paragraph_format.first_line_indent = Cm(0); note.paragraph_format.space_after = Pt(8)
    return doc


def add_cover(doc: Document) -> None:
    p = doc.add_paragraph(); p.paragraph_format.first_line_indent = Cm(0); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for text, size in [("UNIVERSIDAD PRIVADA “FRANZ TAMAYO”", 16), ("FACULTAD DE INGENIERÍA", 14), ("CARRERA DE INGENIERÍA EN SISTEMAS", 13)]:
        r = p.add_run(text + "\n"); r.font.name = "Liberation Sans"; r.font.size = Pt(size); r.bold = True
    logo = BASE / "figuras" / "logo_unifranz.png"
    if logo.exists():
        lp = doc.add_paragraph(); lp.alignment = WD_ALIGN_PARAGRAPH.CENTER; lp.paragraph_format.first_line_indent = Cm(0)
        lp.add_run().add_picture(str(logo), width=Cm(4.2))
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.first_line_indent = Cm(0)
    r = p.add_run("“Sistema Integrado de Ciberseguridad con Machine Learning\npara la Detección de Intrusos, Protección IoT,\nAnálisis de Phishing y Auditoría Web Defensiva”")
    r.bold = True; r.font.name = "Liberation Sans"; r.font.size = Pt(15); r.font.color.rgb = RGBColor.from_string(NAVY)
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.first_line_indent = Cm(0)
    r = p.add_run("PROYECTO DE GRADO\nMetodología Scrum · Arquitectura por capas y hexagonal")
    r.bold = True; r.font.size = Pt(12)
    info = doc.add_table(rows=3, cols=2); info.alignment = WD_TABLE_ALIGNMENT.CENTER; info.autofit = False
    labels = [("ESTUDIANTE:", "Univ. Carlos Daniel Meave Choque"), ("MATERIA:", "Proyecto de grado"), ("DOCENTE:", "Ing. Hilaria Adima Vasquez Duran")]
    for row, (label, value) in zip(info.rows, labels):
        row.cells[0].width = Cm(4); row.cells[1].width = Cm(10)
        for cell, text, bold in ((row.cells[0], label, True), (row.cells[1], value, False)):
            cell.text = text; cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            for p in cell.paragraphs:
                p.paragraph_format.first_line_indent = Cm(0); p.paragraph_format.space_after = Pt(5)
                for r in p.runs: r.font.name = "Liberation Sans"; r.font.size = Pt(11); r.bold = bold
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(14); r = p.add_run("La Paz – Bolivia\n2026"); r.bold = True; r.font.size = Pt(12)
    doc.add_page_break()


def index_line(doc: Document, title: str, page: str, indent: int = 0) -> None:
    p = doc.add_paragraph(style="IndexEntry"); p.paragraph_format.left_indent = Cm(indent * .35)
    p.paragraph_format.tab_stops.add_tab_stop(Cm(15.7 - indent * .35), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
    p.add_run(title); p.add_run("\t" + page)


def add_indexes(doc: Document, entries: list[Entry], pages: dict[str, int]) -> None:
    groups = [
        ("Índice general", [e for e in entries if e.kind == "heading"], 34),
        ("Índice de figuras", [e for e in entries if e.kind == "figure"], 35),
        ("Índice de tablas", [e for e in entries if e.kind == "table"], 35),
    ]
    for title, subset, per_page in groups:
        for start in range(0, len(subset), per_page):
            p = doc.add_paragraph(); p.paragraph_format.first_line_indent = Cm(0)
            r = p.add_run(title); r.bold = True; r.font.name = "Liberation Sans"; r.font.size = Pt(18); r.font.color.rgb = RGBColor.from_string(NAVY)
            p.paragraph_format.space_after = Pt(14)
            for e in subset[start:start+per_page]:
                if e.kind == "figure": label = f"Figura {e.key[1:]}. {e.title}"
                elif e.kind == "table": label = f"Tabla {e.key[1:]}. {e.title}"
                else: label = e.title
                index_line(doc, label, str(pages.get(e.key, "—")), e.level - 1 if e.kind == "heading" else 0)
            doc.add_page_break()


def add_table(doc: Document, block: dict) -> None:
    cap = doc.add_paragraph(style="CaptionCustom"); cap.add_run(f"Tabla {block['number']}. {block['title']}")
    rows = block["rows"]
    if not rows: return
    cols = max(len(r) for r in rows); table = doc.add_table(rows=len(rows), cols=cols)
    table.style = "Table Grid"; table.alignment = WD_TABLE_ALIGNMENT.CENTER; table.autofit = True
    for ri, values in enumerate(rows):
        row = table.rows[ri]; prevent_row_split(row)
        if ri == 0: set_repeat_table_header(row)
        for ci in range(cols):
            cell = row.cells[ci]; cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            set_cell_margins(cell); cell.text = ""
            p = cell.paragraphs[0]; p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.line_spacing = 1.0; p.paragraph_format.space_after = Pt(1)
            add_rich(p, values[ci] if ci < len(values) else "", 8)
            for run in p.runs:
                run.font.name = "Liberation Sans"; run.font.size = Pt(8)
                if ri == 0: run.bold = True; run.font.color.rgb = RGBColor(255, 255, 255)
            if ri == 0: shade(cell, NAVY)
            elif ri % 2 == 0: shade(cell, PALE)
    src = doc.add_paragraph(style="SourceCustom"); src.add_run("Fuente: elaboración propia a partir del análisis del proyecto.")


def add_figure(doc: Document, block: dict) -> None:
    path = BASE / block["path"]
    if not path.exists(): raise FileNotFoundError(path)
    with Image.open(path) as im: w, h = im.size
    max_w, max_h = 15.8, 16.8
    width = max_w; height = width * h / w
    if height > max_h: height = max_h; width = height * w / h
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(6); p.paragraph_format.space_after = Pt(2); p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(path), width=Cm(width), height=Cm(height))
    cap = doc.add_paragraph(style="CaptionCustom"); cap.add_run(f"Figura {block['number']}. {block['title']}")
    src = doc.add_paragraph(style="SourceCustom"); src.add_run("Fuente: elaboración propia con base en el código y las evidencias del repositorio.")


def add_main_section(doc: Document) -> None:
    section = doc.add_section(WD_SECTION.NEW_PAGE)
    section.page_width = Cm(21.59); section.page_height = Cm(27.94)
    section.top_margin = Cm(2.5); section.bottom_margin = Cm(2.4); section.left_margin = Cm(3); section.right_margin = Cm(2.5)
    pg = OxmlElement("w:pgNumType"); pg.set(qn("w:start"), "1"); section._sectPr.append(pg)
    section.header.is_linked_to_previous = False; section.footer.is_linked_to_previous = False
    hp = section.header.paragraphs[0]; hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r = hp.add_run("SIC-ML · Proyecto de grado · 2026"); r.font.name = "Liberation Sans"; r.font.size = Pt(8); r.font.color.rgb = RGBColor.from_string(GRAY)
    add_page_number(section.footer.paragraphs[0])


def render(blocks: list[dict], entries: list[Entry], pages: dict[str, int], output: Path) -> None:
    doc = setup_document(); add_cover(doc); add_indexes(doc, entries, pages); add_main_section(doc)
    first_heading = True
    for block in blocks:
        kind = block["type"]
        if kind == "heading":
            level = block["level"]
            if level == 1 and not first_heading: doc.add_page_break()
            p = doc.add_paragraph(block["text"], style=f"Heading {level}")
            p.paragraph_format.first_line_indent = Cm(0); first_heading = False
        elif kind == "paragraph": add_rich(doc.add_paragraph(), block["text"])
        elif kind == "note": add_rich(doc.add_paragraph(style="NoteCustom"), block["text"])
        elif kind == "bullets":
            for item in block["items"]:
                p = doc.add_paragraph(style="List Bullet"); p.paragraph_format.left_indent = Cm(.8)
                p.paragraph_format.first_line_indent = Cm(-.4); p.paragraph_format.space_after = Pt(3); add_rich(p, item)
        elif kind == "code":
            p = doc.add_paragraph(style="CodeCustom"); p.add_run(block["text"]); shade_paragraph(p)
        elif kind == "table": add_table(doc, block)
        elif kind == "figure": add_figure(doc, block)
        elif kind == "break": doc.add_page_break()
    doc.core_properties.title = "SIC-ML · Proyecto de grado con Scrum y arquitectura por capas–hexagonal"
    doc.core_properties.author = "Carlos Daniel Meave Choque"
    doc.core_properties.subject = "Sistema Integrado de Ciberseguridad con Machine Learning"
    doc.core_properties.keywords = "SIC-ML, Scrum, arquitectura hexagonal, ciberseguridad, machine learning"
    doc.save(output)


def shade_paragraph(paragraph) -> None:
    p_pr = paragraph._p.get_or_add_pPr(); shd = OxmlElement("w:shd"); shd.set(qn("w:fill"), "F3F5F7"); p_pr.append(shd)


def main() -> None:
    pages_path = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    output = Path(sys.argv[2]) if len(sys.argv) > 2 else BASE / "SIC-ML_Proyecto_de_Grado_Scrum.docx"
    pages = json.loads(pages_path.read_text()) if pages_path and pages_path.exists() else {}
    blocks, entries = parse_source(); render(blocks, entries, pages, output)
    (BASE / "estructura.json").write_text(json.dumps([e.__dict__ for e in entries], ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"DOCX: {output}\nBloques: {len(blocks)} · Entradas índice: {len(entries)}")


if __name__ == "__main__": main()
