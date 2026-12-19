from pathlib import Path
from collections import Counter
from docx import Document

files = [
    Path('/home/adalit/Descargas/Copia de SIC-ML_Proyecto_de_Grado_Scrumm.docx'),
    Path('/home/adalit/Descargas/Copia de SIC_ML_Mejorado_Integrado.docx'),
]
for path in files:
    d = Document(path)
    print(f'\n===== {path.name} =====')
    print('paragraphs', len(d.paragraphs), 'tables', len(d.tables), 'sections', len(d.sections))
    print('styles:', Counter((p.style.name if p.style else '') for p in d.paragraphs).most_common())
    for i, p in enumerate(d.paragraphs):
        text = ' '.join(p.text.split())
        if text and (p.style.name.startswith('Heading') or p.style.name in ('Title', 'Subtitle') or len(text) < 120 and (text[0].isdigit() or text.isupper())):
            print(f'P{i:04d} [{p.style.name}]: {text[:220]}')
    print('TABLES')
    for i, t in enumerate(d.tables):
        rows = [[ ' '.join(c.text.split())[:100] for c in row.cells] for row in t.rows[:2]]
        print(i, rows)
