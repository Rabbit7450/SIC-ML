from copy import deepcopy
from pathlib import Path
from shutil import copy2
import re

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt

BASE = Path('SIC-ML_Proyecto_de_Grado_Integrado_APA6.docx')
ISO = Path('/home/adalit/Descargas/ISO_25010_Calidad_SIC-ML(5).docx')
OUT = Path('SIC-ML_Proyecto_de_Grado_Integrado_ISO25010_APA6.docx')

copy2(BASE, OUT)
doc = Document(OUT)
iso = Document(ISO)

def set_font(run, size=12, bold=None, italic=None):
    run.font.name = 'Times New Roman'
    run._element.rPr.rFonts.set(qn('w:ascii'), 'Times New Roman')
    run._element.rPr.rFonts.set(qn('w:hAnsi'), 'Times New Roman')
    run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold
    if italic is not None:
        run.font.italic = italic

def before(anchor, text='', style=None, bold=False, italic=False, align=None):
    e = OxmlElement('w:p')
    anchor._p.addprevious(e)
    p = __import__('docx').text.paragraph.Paragraph(e, anchor._parent)
    if style:
        p.style = style
    if align is not None:
        p.alignment = align
    if text:
        r = p.add_run(text)
        set_font(r, 12, bold=bold, italic=italic)
    return p

def copy_table_before(anchor, source_table):
    tbl = deepcopy(source_table._tbl)
    anchor._p.addprevious(tbl)
    # Table entries retain their original shading/borders. Normalize typography
    # and spacing so they match the integrated APA document.
    from docx.table import Table
    target = Table(tbl, anchor._parent)
    for ri, row in enumerate(target.rows):
        for cell in row.cells:
            for p in cell.paragraphs:
                p.paragraph_format.line_spacing = 1
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.first_line_indent = Inches(0)
                for run in p.runs:
                    set_font(run, 9, bold=(True if ri < 2 and source_table is iso.tables[2] else (True if ri == 0 else None)))
    return target

anchor = next((p for p in doc.paragraphs if p.style.name == 'Heading 2' and p.text.strip().startswith('5.9.')), None)
if anchor is None:
    raise RuntimeError('No se encontró el punto de inserción 5.9.')

# Only the evidence tables that feed a calculation or report a SIC-ML result are
# retained. Definition-only and scale-only tables are intentionally omitted.
before(anchor, '5.8.7. Evaluación de calidad ISO/IEC 25010', 'Heading 3')
before(anchor, 'La evaluación complementa las pruebas funcionales del prototipo con indicadores de funcionalidad, facilidad de uso, mantenibilidad y portabilidad. Se conservan los valores, tablas y cálculos que se relacionan directamente con SIC-ML; las descripciones generales del estándar y las escalas sin datos del sistema se omiten para evitar repetición. Los resultados corresponden al entorno de laboratorio y no constituyen una certificación de producción (ISO/IEC, 2011).', 'Normal')

before(anchor, 'Funcionalidad', 'Heading 4')
before(anchor, 'La estimación por puntos de función parte del inventario verificable de entradas, salidas, peticiones, archivos lógicos e interfaces del prototipo.', 'Normal')
before(anchor, 'Tabla 65. Inventario de componentes para el cálculo funcional de SIC-ML', 'CaptionCustom', bold=True)
copy_table_before(anchor, iso.tables[1])
before(anchor, 'Fuente: elaboración propia con base en el prototipo SIC-ML.', 'SourceCustom', italic=True, align=WD_ALIGN_PARAGRAPH.CENTER)
before(anchor, 'Tabla 66. Cálculo de puntos de función sin ajuste', 'CaptionCustom', bold=True)
copy_table_before(anchor, iso.tables[2])
before(anchor, 'Fuente: elaboración propia con base en el prototipo SIC-ML.', 'SourceCustom', italic=True, align=WD_ALIGN_PARAGRAPH.CENTER)
before(anchor, 'Tabla 67. Factores generales de complejidad aplicados al cálculo funcional', 'CaptionCustom', bold=True)
copy_table_before(anchor, iso.tables[3])
before(anchor, 'Fuente: elaboración propia con base en el prototipo SIC-ML.', 'SourceCustom', italic=True, align=WD_ALIGN_PARAGRAPH.CENTER)
before(anchor, 'De la Tabla 66 se obtiene una cuenta total (CT) de 343. La suma de los catorce factores de complejidad de la Tabla 67 es ΣFi = 52. Por tanto, PF ajustados = CT × (0,85 + 0,01 × ΣFi) = 343 × (0,85 + 0,52) = 469,91. Como referencia de cobertura relativa, PF esperado = 343 × (1 + 0,01 × 52) = 521,36; en consecuencia, 469,91 / 521,36 × 100 = 90,13 %.', 'Normal')

before(anchor, 'Resultados de uso y mantenimiento', 'Heading 4')
before(anchor, 'La facilidad de uso se resume con la valoración de trece usuarios del prototipo. El promedio consolidado es 90 %; se conserva la evidencia tabulada que respalda dicho valor.', 'Normal')
before(anchor, 'Tabla 68. Resultados de facilidad de uso del sistema', 'CaptionCustom', bold=True)
copy_table_before(anchor, iso.tables[5])
before(anchor, 'Fuente: elaboración propia; muestra de 13 usuarios.', 'SourceCustom', italic=True, align=WD_ALIGN_PARAGRAPH.CENTER)
before(anchor, 'Para mantenimiento correctivo, el tiempo medio estimado es (0,75 h + 1,50 h) / 2 = 1,125 h. Frente a una jornada de 8 h, la capacidad de mantenimiento estimada es 1 − (1,125 / 8) = 0,8594, equivalente a 85,94 %. La fiabilidad registrada durante desarrollo y pruebas es 98,83 %; además, las siete ejecuciones del orquestador de correo reportadas en la evidencia se realizaron sin fallos. Estos valores se interpretan como evidencia de laboratorio.', 'Normal')

before(anchor, 'Portabilidad', 'Heading 4')
before(anchor, 'La portabilidad se valora a partir de instalación, ajuste y adaptación. El cálculo se conserva porque refleja dependencias reales del sistema: Python, Next.js, PostgreSQL, Docker Compose, Elasticsearch, MQTT y la restricción de Suricata para captura real en Linux.', 'Normal')
before(anchor, 'Tabla 69. Factores técnicos ponderados para portabilidad de SIC-ML', 'CaptionCustom', bold=True)
copy_table_before(anchor, iso.tables[6])
before(anchor, 'Fuente: elaboración propia, adaptado de la evaluación técnica del proyecto.', 'SourceCustom', italic=True, align=WD_ALIGN_PARAGRAPH.CENTER)
before(anchor, 'Con valoraciones de instalación = 4, ajuste = 4 y adaptación = 3, la portabilidad estimada es (4 + 4 + 3) / 15 = 0,7333, es decir, 73,33 %. El resultado identifica una oportunidad concreta: desacoplar progresivamente los clientes externos de Elasticsearch y MQTT.', 'Normal')

before(anchor, 'Resumen de métricas', 'Heading 4')
before(anchor, 'Tabla 70. Métricas de calidad consolidadas de SIC-ML', 'CaptionCustom', bold=True)
copy_table_before(anchor, iso.tables[8])
before(anchor, 'Fuente: elaboración propia; resultados del entorno de desarrollo y pruebas.', 'SourceCustom', italic=True, align=WD_ALIGN_PARAGRAPH.CENTER)

# Insert corresponding manual index-of-tables entries immediately before the
# existing list of figures; this preserves the document's established menu.
figure_entry = next((p for p in doc.paragraphs if p.style.name == 'IndexEntry' and p.text.strip().startswith('Figura 1.')), None)
if figure_entry is not None:
    titles = [
        'Tabla 65. Inventario de componentes para el cálculo funcional de SIC-ML',
        'Tabla 66. Cálculo de puntos de función sin ajuste',
        'Tabla 67. Factores generales de complejidad aplicados al cálculo funcional',
        'Tabla 68. Resultados de facilidad de uso del sistema',
        'Tabla 69. Factores técnicos ponderados para portabilidad de SIC-ML',
        'Tabla 70. Métricas de calidad consolidadas de SIC-ML',
    ]
    for title in titles:
        p = before(figure_entry, style='IndexEntry')
        r = p.add_run(title + '\t—')
        set_font(r, 12)

# Add a concise APA reference if it does not already exist.
bib_anchor = next((p for p in doc.paragraphs if p.style.name == 'Heading 1' and p.text.strip().lower() in ('anexos', 'anexo')), None)
if bib_anchor is not None:
    ref = before(bib_anchor, 'International Organization for Standardization. (2011). ISO/IEC 25010:2011 systems and software engineering—Systems and software quality requirements and evaluation (SQuaRE)—System and software quality models.', 'Normal')
    ref.paragraph_format.left_indent = Inches(.5)
    ref.paragraph_format.first_line_indent = Inches(-.5)
    ref.paragraph_format.line_spacing = 2

# Re-sequence every table caption in document order. The new ISO evidence is
# inserted within chapter 5, so numbers that follow it must shift as well.
caption_map = {}
table_number = 0
for p in doc.paragraphs:
    if p.style.name == 'CaptionCustom' and p.text.strip().startswith('Tabla '):
        table_number += 1
        match = re.match(r'^Tabla\s+\d+\.\s*(.*)$', p.text.strip())
        title = match.group(1) if match else p.text.strip()
        caption_map[title] = table_number
        p.text = f'Tabla {table_number}. {title}'
        for run in p.runs:
            set_font(run, 12, bold=True)

# Keep the manual table menu synchronized with the renumbered captions.
for p in doc.paragraphs:
    if p.style.name != 'IndexEntry' or not p.text.strip().startswith('Tabla '):
        continue
    raw = p.text.strip().split('\t', 1)[0]
    match = re.match(r'^Tabla\s+\d+\.\s*(.*)$', raw)
    if match and match.group(1) in caption_map:
        p.text = f"Tabla {caption_map[match.group(1)]}. {match.group(1)}\t—"
        for run in p.runs:
            set_font(run, 12)

# Rebuild the table menu as one ordered sequence. The original document places
# the figures and tables in separate manual menus, so adding entries before the
# first figure would otherwise put the new rows ahead of Tables 1–57.
table_menu_entries = [p for p in doc.paragraphs if p.style.name == 'IndexEntry' and p.text.strip().startswith('Tabla ')]
menu_anchor = next((p for p in doc.paragraphs if p.style.name == 'IndexEntry' and p.text.strip().startswith('Figura 1.')), None)
if menu_anchor is not None:
    ordered_titles = sorted(caption_map.items(), key=lambda item: item[1])
    for title, number in ordered_titles:
        e = OxmlElement('w:p')
        menu_anchor._p.addprevious(e)
        p = __import__('docx').text.paragraph.Paragraph(e, menu_anchor._parent)
        p.style = 'IndexEntry'
        r = p.add_run(f'Tabla {number}. {title}\t—')
        set_font(r, 12)
    for p in table_menu_entries:
        p._element.getparent().remove(p._element)

doc.save(OUT)
print(OUT.resolve())
