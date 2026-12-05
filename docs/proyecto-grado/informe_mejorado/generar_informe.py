#!/usr/bin/env python3
"""Genera el informe corregido de Adalit Ticona a partir de documento_fuente.md."""
from __future__ import annotations

import json
import sys
from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE.parent))
import generar_documento as base  # noqa: E402

base.BASE = BASE
base.SOURCE = BASE / "documento_fuente.md"


def add_cover(doc: Document) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for text, size in [
        ("UNIVERSIDAD PRIVADA “FRANZ TAMAYO”", 16),
        ("FACULTAD DE INGENIERÍA", 14),
        ("CARRERA DE INGENIERÍA EN SISTEMAS", 13),
    ]:
        run = p.add_run(text + "\n")
        run.font.name = "Liberation Sans"
        run.font.size = Pt(size)
        run.bold = True
    logo = BASE / "figuras" / "logo_unifranz.png"
    if logo.exists():
        lp = doc.add_paragraph()
        lp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        lp.paragraph_format.first_line_indent = Cm(0)
        lp.add_run().add_picture(str(logo), width=Cm(3.6))
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    title = (
        "“SIC-ML: PLATAFORMA DE CIBERSEGURIDAD CON MACHINE LEARNING\n"
        "PARA LA GESTIÓN DE ALERTAS Y LA DETECCIÓN DE INTRUSIONES\n"
        "EN UN ENTORNO CONTROLADO”"
    )
    run = p.add_run(title)
    run.bold = True
    run.font.name = "Liberation Sans"
    run.font.size = Pt(14)
    run.font.color.rgb = base.RGBColor.from_string(base.NAVY)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    run = p.add_run("PROYECTO DE GRADO\nCASO ACADÉMICO: “DESMART LTDA.”")
    run.bold = True
    run.font.size = Pt(12)
    info = doc.add_table(rows=3, cols=2)
    info.alignment = WD_TABLE_ALIGNMENT.CENTER
    info.autofit = False
    labels = [
        ("ESTUDIANTE:", "Univ. Adalit Ticona Torrez"),
        ("MATERIA:", "Ingeniería de Software"),
        ("DOCENTE:", "Ing. Hilaria Adima Vasquez Duran"),
    ]
    for row, (label, value) in zip(info.rows, labels):
        row.cells[0].width = Cm(4)
        row.cells[1].width = Cm(10)
        for cell, text, bold in ((row.cells[0], label, True), (row.cells[1], value, False)):
            cell.text = text
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            for paragraph in cell.paragraphs:
                paragraph.paragraph_format.first_line_indent = Cm(0)
                paragraph.paragraph_format.space_after = Pt(4)
                for item in paragraph.runs:
                    item.font.name = "Liberation Sans"
                    item.font.size = Pt(11)
                    item.bold = bold
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(10)
    run = p.add_run("La Paz – Bolivia\n2026")
    run.bold = True
    run.font.size = Pt(12)
    doc.add_page_break()


def add_figure(doc: Document, block: dict) -> None:
    path = BASE / block["path"]
    if not path.exists():
        raise FileNotFoundError(path)
    with base.Image.open(path) as image:
        width_px, height_px = image.size
    max_width, max_height = 15.8, 15.8
    width = max_width
    height = width * height_px / width_px
    if height > max_height:
        height = max_height
        width = height * width_px / height_px
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(5)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(path), width=Cm(width), height=Cm(height))
    caption = doc.add_paragraph(style="CaptionCustom")
    caption.add_run(f"Figura {block['number']}. {block['title']}")
    source = doc.add_paragraph(style="SourceCustom")
    source.add_run("Fuente: elaboración propia.")


def render(blocks: list[dict], entries: list[base.Entry], pages: dict[str, int], output: Path) -> None:
    """Replica el render base y evita páginas vacías antes de capítulos."""
    doc = base.setup_document()
    add_cover(doc)
    base.add_indexes(doc, entries, pages)
    base.add_main_section(doc)
    first_heading = True
    for block in blocks:
        kind = block["type"]
        if kind == "heading":
            level = block["level"]
            p = doc.add_paragraph(block["text"], style=f"Heading {level}")
            if level == 1 and not first_heading:
                p.paragraph_format.page_break_before = True
            p.paragraph_format.first_line_indent = Cm(0)
            first_heading = False
        elif kind == "paragraph":
            base.add_rich(doc.add_paragraph(), block["text"])
        elif kind == "note":
            base.add_rich(doc.add_paragraph(style="NoteCustom"), block["text"])
        elif kind == "bullets":
            for item in block["items"]:
                p = doc.add_paragraph(style="List Bullet")
                p.paragraph_format.left_indent = Cm(.8)
                p.paragraph_format.first_line_indent = Cm(-.4)
                p.paragraph_format.space_after = Pt(3)
                base.add_rich(p, item)
        elif kind == "code":
            p = doc.add_paragraph(style="CodeCustom")
            p.add_run(block["text"])
            base.shade_paragraph(p)
        elif kind == "table":
            base.add_table(doc, block)
        elif kind == "figure":
            add_figure(doc, block)
        elif kind == "break":
            doc.add_page_break()
    doc.save(output)


def main() -> None:
    pages_path = Path(sys.argv[1]) if len(sys.argv) > 1 else BASE / "paginas.json"
    output = Path(sys.argv[2]) if len(sys.argv) > 2 else BASE / "SIC-ML_Informe_Mejorado_Adalit_Ticona.docx"
    pages = json.loads(pages_path.read_text(encoding="utf-8")) if pages_path.exists() else {}
    base.add_cover = add_cover
    base.add_figure = add_figure
    blocks, entries = base.parse_source()
    render(blocks, entries, pages, output)
    (BASE / "estructura.json").write_text(
        json.dumps([entry.__dict__ for entry in entries], ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    doc = Document(output)
    doc.core_properties.title = "SIC-ML: informe de proyecto de grado corregido"
    doc.core_properties.author = "Adalit Ticona Torrez"
    doc.core_properties.subject = "Módulo administrativo e IDS con Machine Learning — caso académico DESMART LTDA."
    doc.core_properties.keywords = "SIC-ML, DESMART, IDS, Machine Learning, Scrum, ISO/IEC 25010"
    doc.save(output)
    print(f"DOCX: {output}\nBloques: {len(blocks)} · Entradas de índice: {len(entries)}")


if __name__ == "__main__":
    main()
