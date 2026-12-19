from copy import deepcopy
from pathlib import Path
from shutil import copy2

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt

SOURCE = Path('/home/adalit/Descargas/Copia de SIC-ML_Proyecto_de_Grado_Scrumm.docx')
OUT = Path('SIC-ML_Proyecto_de_Grado_Integrado_APA6.docx')

copy2(SOURCE, OUT)
doc = Document(OUT)

def set_font(obj, size=12, bold=None, italic=None):
    obj.font.name = 'Times New Roman'
    obj._element.rPr.rFonts.set(qn('w:ascii'), 'Times New Roman')
    obj._element.rPr.rFonts.set(qn('w:hAnsi'), 'Times New Roman')
    obj.font.size = Pt(size)
    if bold is not None:
        obj.font.bold = bold
    if italic is not None:
        obj.font.italic = italic

def set_style(name, size=12, bold=False, align=None, double=True):
    st = doc.styles[name]
    set_font(st, size=size, bold=bold)
    pf = st.paragraph_format
    pf.line_spacing = 2 if double else 1
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    if align is not None:
        pf.alignment = align
    return st

# APA 6 page geometry and typography.
for section in doc.sections:
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    section.header_distance = Inches(.5)
    section.footer_distance = Inches(.5)

normal = set_style('Normal', 12, False, WD_ALIGN_PARAGRAPH.LEFT, True)
normal.paragraph_format.first_line_indent = Inches(.5)

for name, level, align in [
    ('Heading 1', 1, WD_ALIGN_PARAGRAPH.CENTER),
    ('Heading 2', 2, WD_ALIGN_PARAGRAPH.LEFT),
    ('Heading 3', 3, WD_ALIGN_PARAGRAPH.LEFT),
    ('Heading 4', 4, WD_ALIGN_PARAGRAPH.LEFT),
    ('Heading 5', 5, WD_ALIGN_PARAGRAPH.LEFT),
]:
    st = set_style(name, 12, True, align, True)
    st.paragraph_format.keep_with_next = True
    st.paragraph_format.first_line_indent = Inches(0)
    if level == 1:
        st.paragraph_format.page_break_before = True

for name in ('IndexEntry', 'CaptionCustom'):
    st = set_style(name, 12, False, WD_ALIGN_PARAGRAPH.LEFT, True)
    st.paragraph_format.first_line_indent = Inches(0)
source = set_style('SourceCustom', 10, False, WD_ALIGN_PARAGRAPH.CENTER, False)
source.font.italic = True
note = set_style('NoteCustom', 10, False, WD_ALIGN_PARAGRAPH.LEFT, False)

# APA-style header replaces the former "Página n" footer.
for section in doc.sections:
    for p in section.footer.paragraphs:
        p.clear()
    hp = section.header.paragraphs[0]
    hp.clear()
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    hp.paragraph_format.line_spacing = 1
    hp.paragraph_format.space_after = Pt(0)
    run = hp.add_run('SIC-ML    ')
    set_font(run, 12)
    fld = OxmlElement('w:fldSimple')
    fld.set(qn('w:instr'), 'PAGE')
    hp._p.append(fld)

# Preserve body emphasis while enforcing Times New Roman. Do not force direct
# bold/italic values so citations, table headers and authored emphasis survive.
for p in doc.paragraphs:
    for r in p.runs:
        set_font(r, 12)
    if p.style.name == 'Normal':
        p.paragraph_format.line_spacing = 2
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        if p.paragraph_format.first_line_indent is None:
            p.paragraph_format.first_line_indent = Inches(.5)

# Tables are APA-readable at 10 pt, single spaced, without body indents.
for table in doc.tables:
    for r_i, row in enumerate(table.rows):
        for cell in row.cells:
            for p in cell.paragraphs:
                p.paragraph_format.line_spacing = 1
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.first_line_indent = Inches(0)
                for r in p.runs:
                    set_font(r, 10, bold=(True if r_i == 0 else None))

# Correct terminology and remove provisional publishing notes.
for p in doc.paragraphs:
    low = p.text.lower()
    if 'proyecto unipersonal' in low:
        p.text = p.text.replace('proyecto unipersonal', 'proyecto individual').replace('Proyecto unipersonal', 'Proyecto individual')
    if 'las imágenes se insertarán' in low:
        p.text = ''
    if '.2.10' in p.text:
        p.text = p.text.replace('.2.10', '9.2.10')

# Add the requested course field into the cover's text box, retaining the
# teacher names already present there.
for t in doc.part.element.xpath('.//w:txbxContent//w:t'):
    if (t.text or '').strip().upper() == 'ESTUDIANTE':
        cover_p = t
        while cover_p.tag != qn('w:p'):
            cover_p = cover_p.getparent()
        target = cover_p.getprevious()
        while target is not None and target.tag != qn('w:p'):
            target = target.getprevious()
        if target is not None:
            for child in list(target):
                target.remove(child)
            pPr = OxmlElement('w:pPr')
            jc = OxmlElement('w:jc'); jc.set(qn('w:val'), 'center'); pPr.append(jc)
            target.append(pPr)
            r = OxmlElement('w:r')
            rPr = OxmlElement('w:rPr')
            fonts = OxmlElement('w:rFonts')
            fonts.set(qn('w:ascii'), 'Times New Roman'); fonts.set(qn('w:hAnsi'), 'Times New Roman')
            rPr.append(fonts)
            b = OxmlElement('w:b'); rPr.append(b)
            sz = OxmlElement('w:sz'); sz.set(qn('w:val'), '24'); rPr.append(sz)
            r.append(rPr)
            tx = OxmlElement('w:t'); tx.text = 'MATERIA: PROYECTO DE GRADO'; r.append(tx)
            target.append(r)
        break

# Integrate the substantive conceptual contribution from the shorter version.
insert_after = next((p for p in doc.paragraphs if p.style.name == 'Heading 3' and p.text.strip().startswith('1.3. Argumentación')), None)
if insert_after is not None:
    content = [
        ('1.2.4. Marco conceptual integrado', 'Heading 4'),
        ('Los sistemas de detección de intrusiones pueden basarse en firmas o en anomalías. Los primeros identifican patrones conocidos; los segundos modelan comportamientos esperados para advertir desviaciones y, por ello, aportan capacidad de detección frente a amenazas nuevas. El uso de NSL-KDD permite una línea base con menos duplicados que KDD Cup 99, mientras que CIC-IDS2017 se reconoce como una alternativa para evaluaciones posteriores con tráfico más contemporáneo (Tavallaee et al., 2009; Sharafaldin et al., 2018).', 'Normal'),
        ('En el componente IoT, las restricciones de memoria, procesamiento y energía justifican el empleo de mecanismos de criptografía ligera. El diseño integra cifrado autenticado, autenticación de mensajes, nonces contra repetición y control de frecuencia en el gateway. Estas medidas se analizan junto con el coste de comunicación para evitar que la protección invalide la viabilidad del prototipo (Nir & Langley, 2018).', 'Normal'),
        ('El análisis anti-phishing combina señales de URL y del mensaje con verificaciones de SPF, DKIM y DMARC. La priorización de vulnerabilidades web se fundamenta en OWASP Top 10, y la plataforma utiliza Suricata con EVE JSON, Elasticsearch, Filebeat, Next.js, PostgreSQL, Python y servicios de Machine Learning como componentes de apoyo. Esta síntesis incorpora y actualiza el marco conceptual de la versión preliminar (OWASP Foundation, 2021).', 'Normal'),
    ]
    for text, style in content:
        e = OxmlElement('w:p')
        insert_after._p.addprevious(e)
        p = __import__('docx').text.paragraph.Paragraph(e, insert_after._parent)
        p.style = style
        p.add_run(text)
    # Keep the manual index synchronized with the inserted integrated section.
    index_anchor = next((p for p in doc.paragraphs if p.style.name == 'IndexEntry' and p.text.startswith('1.2.3.2.')), None)
    if index_anchor is not None:
        e = OxmlElement('w:p')
        index_anchor._p.addnext(e)
        p = __import__('docx').text.paragraph.Paragraph(e, index_anchor._parent)
        p.style = 'IndexEntry'
        p.add_run('1.2.4. Marco conceptual integrado\t—')

# The review required that Figures 3 and 9 show the IDS and IoT diagrams.
# Exchange the actual drawing elements with the already verified module diagrams,
# then update captions and the corresponding figure index entries.
def caption(text):
    return next((p for p in doc.paragraphs if p.text.strip() == text), None)
def drawing_before(p):
    el = p._p.getprevious()
    while el is not None:
        if el.xpath('.//w:drawing'):
            return el
        el = el.getprevious()
    return None
def swap_drawings(a, b):
    da = a.xpath('.//w:drawing')
    db = b.xpath('.//w:drawing')
    if da and db:
        pa, pb = da[0].getparent(), db[0].getparent()
        ia, ib = list(pa).index(da[0]), list(pb).index(db[0])
        ca, cb = deepcopy(da[0]), deepcopy(db[0])
        pa.remove(da[0]); pb.remove(db[0])
        pa.insert(ia, cb); pb.insert(ib, ca)

fig3, fig9 = caption('Figura 3. Cadena de consistencia entre problema, objetivo y resultado'), caption('Figura 9. Casos de uso de identidad, roles y administración')
fig10, fig11 = caption('Figura 10. Casos de uso de detección de intrusiones y modelos'), caption('Figura 11. Casos de uso de telemetría IoT protegida')
if all((fig3, fig9, fig10, fig11)):
    swap_drawings(drawing_before(fig3), drawing_before(fig10))
    swap_drawings(drawing_before(fig9), drawing_before(fig11))
    fig3.text = 'Figura 3. Diagrama de casos de uso del módulo IDS'
    fig9.text = 'Figura 9. Diagrama de casos de uso del módulo IoT: cifrado de payloads'
    fig10.text = 'Figura 10. Cadena de consistencia entre problema, objetivo y resultado'
    fig11.text = 'Figura 11. Casos de uso de identidad, roles y administración'
    replacements = {
        'Figura 3. Cadena de consistencia entre problema, objetivo y resultado': 'Figura 3. Diagrama de casos de uso del módulo IDS',
        'Figura 9. Casos de uso de identidad, roles y administración': 'Figura 9. Diagrama de casos de uso del módulo IoT: cifrado de payloads',
        'Figura 10. Casos de uso de detección de intrusiones y modelos': 'Figura 10. Cadena de consistencia entre problema, objetivo y resultado',
        'Figura 11. Casos de uso de telemetría IoT protegida': 'Figura 11. Casos de uso de identidad, roles y administración',
    }
    for p in doc.paragraphs:
        for old, new in replacements.items():
            if p.style.name == 'IndexEntry' and old in p.text:
                p.text = p.text.replace(old, new)

# Captions are sequenced in their visual order; this removes duplicate table
# numbering left by earlier versions and keeps the index consistent.
table_no = 0
for p in doc.paragraphs:
    if p.style.name == 'CaptionCustom' and p.text.strip().startswith('Tabla '):
        table_no += 1
        title = p.text.strip().split('.', 1)[1].strip() if '.' in p.text else ''
        p.text = f'Tabla {table_no}. {title}'

# Reference list: APA hanging indent, no first-line indent.
in_refs = False
for p in doc.paragraphs:
    if p.text.strip().lower() in ('bibliografía', 'referencias'):
        in_refs = True
        continue
    if in_refs and p.text.strip().lower().startswith('anexos'):
        in_refs = False
    if in_refs and p.text.strip():
        p.paragraph_format.left_indent = Inches(.5)
        p.paragraph_format.first_line_indent = Inches(-.5)
        p.paragraph_format.line_spacing = 2
        for r in p.runs:
            set_font(r, 12)

doc.save(OUT)
print(OUT.resolve())
