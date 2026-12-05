#!/usr/bin/env python3
"""Maquetación del cuerpo, control documental e índices ISO/IEC 25010."""
from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

import estilo_iso as style

BASE = Path(__file__).resolve().parent
base = style.base


def add_control(doc: Document) -> None:
    style.centered(doc, "CONTROL DEL DOCUMENTO", 17, navy=True)
    rows = [
        ("Proyecto", "SIC-ML — Sistema Integrado de Ciberseguridad con Machine Learning"),
        ("Documento", "Aplicación de ISO/IEC 25010:2023 y planillas de Puntos de Función"),
        ("Versión y fecha", "1.0 · 24 de noviembre de 2026"),
        ("Autor", "Adalit Ticona Torrez"),
        ("Plantilla base", "APLICACIÓN DE LA 25010.docx · planillas 25–29"),
        ("Referencia de código", "Copia de trabajo local · base Git 849d50e del 23/11/2026"),
        ("Resultado general", "Evaluación parcial con brechas de verificación; no constituye certificación"),
    ]
    table = doc.add_table(rows=len(rows) + 1, cols=2)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.cell(0, 0).text = "Campo"
    table.cell(0, 1).text = "Definición"
    for ri, values in enumerate(rows, 1):
        table.cell(ri, 0).text, table.cell(ri, 1).text = values
    for ri, row in enumerate(table.rows):
        base.prevent_row_split(row)
        for cell in row.cells:
            base.set_cell_margins(cell, 80, 100, 80, 100)
            if ri == 0:
                base.shade(cell, base.NAVY)
            elif ri % 2 == 0:
                base.shade(cell, base.PALE)
            for p in cell.paragraphs:
                p.paragraph_format.first_line_indent = Cm(0)
                p.paragraph_format.line_spacing = 1.0
                for r in p.runs:
                    r.font.name = "Liberation Sans"
                    r.font.size = Pt(9)
                    if ri == 0:
                        r.bold = True
                        r.font.color.rgb = base.RGBColor(255, 255, 255)
    p = doc.add_paragraph(style="NoteCustom")
    p.add_run("Criterio de lectura: V = verificado; MD = medido con desviación; EE = evidencia estática; P = pendiente. Los Puntos de Función miden tamaño y no se suman a una supuesta puntuación ISO.")


def add_main_section(doc: Document) -> None:
    section = doc.add_section(WD_SECTION.NEW_PAGE)
    style.a4(section)
    pg = OxmlElement("w:pgNumType")
    pg.set(qn("w:start"), "1")
    section._sectPr.append(pg)
    section.header.is_linked_to_previous = False
    section.footer.is_linked_to_previous = False
    hp = section.header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r = hp.add_run("SIC-ML · ISO/IEC 25010:2023 · Evaluación de calidad")
    r.font.name = "Liberation Sans"
    r.font.size = Pt(8)
    r.font.color.rgb = base.RGBColor.from_string(base.GRAY)
    base.add_page_number(section.footer.paragraphs[0])


def render(blocks: list[dict], entries: list[base.Entry], pages: dict[str, int], output: Path) -> None:
    doc = base.setup_document()
    style.a4(doc.sections[0])
    style.add_cover(doc)
    add_control(doc)
    doc.add_page_break()
    base.add_indexes(doc, entries, pages)
    add_main_section(doc)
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
                base.add_rich(p, item)
        elif kind == "code":
            p = doc.add_paragraph(style="CodeCustom")
            p.add_run(block["text"])
            base.shade_paragraph(p)
        elif kind == "table":
            base.add_table(doc, block)
        elif kind == "break":
            doc.add_page_break()
    doc.core_properties.title = "SIC-ML — Aplicación de ISO/IEC 25010:2023"
    doc.core_properties.author = "Adalit Ticona Torrez"
    doc.core_properties.subject = "Métricas de calidad, Puntos de Función y evaluación del producto software"
    doc.core_properties.keywords = "SIC-ML, ISO/IEC 25010:2023, SQuaRE, Puntos de Función, calidad"
    doc.core_properties.comments = "Generado a partir de la plantilla y planillas suministradas por el usuario."
    doc.save(output)
