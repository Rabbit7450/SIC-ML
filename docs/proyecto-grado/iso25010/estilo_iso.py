#!/usr/bin/env python3
"""Estilo, formato A4 y portada del documento ISO/IEC 25010."""
from __future__ import annotations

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


def a4(section) -> None:
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.5)
    section.bottom_margin = Cm(2.4)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.5)
    section.header_distance = Cm(1.1)
    section.footer_distance = Cm(1.1)


def centered(doc: Document, text: str, size: int, *, bold: bool = True, navy: bool = False):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    r = p.add_run(text)
    r.font.name = "Liberation Sans"
    r.font.size = Pt(size)
    r.bold = bold
    if navy:
        r.font.color.rgb = base.RGBColor.from_string(base.NAVY)
    return p


def add_cover(doc: Document) -> None:
    centered(doc, "UNIVERSIDAD PRIVADA “FRANZ TAMAYO”\nFACULTAD DE INGENIERÍA\nCARRERA DE INGENIERÍA EN SISTEMAS", 15)
    logo = BASE.parent / "informe_mejorado" / "figuras" / "logo_unifranz.png"
    if logo.exists():
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Cm(0)
        p.add_run().add_picture(str(logo), width=Cm(3.5))
    centered(doc, "APLICACIÓN DE LA NORMA\nISO/IEC 25010:2023", 20, navy=True)
    centered(doc, "MÉTRICAS Y EVALUACIÓN DE CALIDAD\nDEL PRODUCTO SOFTWARE SIC-ML", 14, navy=True)
    centered(doc, "PROYECTO DE GRADO · CASO ACADÉMICO DESMART LTDA.", 11)
    info = doc.add_table(rows=3, cols=2)
    info.alignment = WD_TABLE_ALIGNMENT.CENTER
    labels = [
        ("ESTUDIANTE:", "Univ. Adalit Ticona Torrez"),
        ("MATERIA:", "Ingeniería de Software"),
        ("DOCENTE:", "Ing. Hilaria Adima Vasquez Duran"),
    ]
    for row, values in zip(info.rows, labels):
        for cell, text in zip(row.cells, values):
            cell.text = text
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            for p in cell.paragraphs:
                p.paragraph_format.first_line_indent = Cm(0)
                for r in p.runs:
                    r.font.name = "Liberation Sans"
                    r.font.size = Pt(10)
    centered(doc, "La Paz – Bolivia\n2026", 12)
    doc.add_page_break()
