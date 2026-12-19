from copy import deepcopy
from pathlib import Path
from tempfile import NamedTemporaryFile
from zipfile import ZIP_DEFLATED, ZipFile

from docx import Document
from docx.enum.text import WD_BREAK
from lxml import etree


SOURCE = Path('/home/adalit/Descargas/Copia de SIC-ML_Proyecto_de_Grado_Scrumm.docx')
OUTPUT = Path('/home/adalit/Descargas/SIC-ML-main/SIC-ML_Proyecto_de_Grado_Consolidado_Corregido.docx')
W_NS = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
NS = {'w': W_NS}


def insert_after(paragraph, text, style):
    """Create a styled paragraph and place it immediately after `paragraph`."""
    document = paragraph.part.document
    inserted = document.add_paragraph(text, style=style)
    paragraph._p.addnext(inserted._p)
    return inserted


def add_context_levels(document):
    target = next(
        p for p in document.paragraphs
        if p.text.strip() == '3.1. Problemática'
    )
    heading = insert_after(target, '3.1.1. Contexto macro, meso y micro', 'Heading 3')
    macro = insert_after(
        heading,
        'Nivel macro. La transformación digital, la expansión de los servicios conectados y el aumento de incidentes de seguridad amplían la superficie de ataque de las organizaciones. En este escenario, la detección de anomalías, la protección de telemetría y el análisis de señales de phishing deben tratarse como capacidades complementarias.',
        'Normal',
    )
    meso = insert_after(
        macro,
        'Nivel meso (Bolivia). Las pequeñas y medianas organizaciones bolivianas enfrentan restricciones de presupuesto, disponibilidad limitada de especialistas y una madurez desigual de monitoreo continuo. El contexto nacional y regulatorio se fundamenta en las fuentes resumidas en la Tabla 2, en particular la Ley N.º 164, la Ley N.º 223 y el Modelo de Seguridad y Privacidad de la Información (MOSPI) de AGETIC.',
        'Normal',
    )
    insert_after(
        meso,
        'Nivel micro (entorno de estudio). SIC-ML se valida en un laboratorio académico local de La Paz, con servicios de análisis, persistencia, observabilidad y, cuando esté disponible, nodos ESP32 conectados a una red Wi-Fi propia. El alcance controlado permite evaluar el prototipo sin atribuir a una institución necesidades operativas ni resultados de producción que no estén respaldados por evidencias.',
        'Normal',
    )


def update_cover_textbox(path):
    """Fill the missing cover fields while preserving the existing drawing layout."""
    with ZipFile(path, 'r') as source_zip:
        parts = {name: source_zip.read(name) for name in source_zip.namelist()}

    root = etree.fromstring(parts['word/document.xml'])
    teacher_paragraphs = []
    for paragraph in root.xpath('.//w:p', namespaces=NS):
        text = ''.join(paragraph.xpath('.//w:t/text()', namespaces=NS)).strip()
        if text == 'DOCENTE:':
            teacher_paragraphs.append(paragraph)

    if not teacher_paragraphs:
        raise RuntimeError('No se encontró el campo DOCENTE en la carátula.')

    teacher = teacher_paragraphs[0]
    text_nodes = teacher.xpath('.//w:t', namespaces=NS)
    text_nodes[0].text = 'DOCENTE: ______________________________'
    for node in text_nodes[1:]:
        node.text = ''

    subject = deepcopy(teacher)
    subject_nodes = subject.xpath('.//w:t', namespaces=NS)
    subject_nodes[0].text = 'MATERIA: PROYECTO DE GRADO'
    for node in subject_nodes[1:]:
        node.text = ''
    teacher.addnext(subject)
    parts['word/document.xml'] = etree.tostring(root, xml_declaration=True, encoding='UTF-8', standalone=True)

    with ZipFile(path, 'w', ZIP_DEFLATED) as output_zip:
        for name, content in parts.items():
            output_zip.writestr(name, content)


document = Document(SOURCE)
add_context_levels(document)
document.save(OUTPUT)
update_cover_textbox(OUTPUT)
print(OUTPUT)
