#!/usr/bin/env python3
"""Compila DOCX/PDF, completa índices y verifica la entrega."""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path

from docx import Document
from pypdf import PdfReader

BASE = Path(__file__).resolve().parent
DOCX = BASE / "SIC-ML_Informe_Mejorado_Adalit_Ticona.docx"
PDF = DOCX.with_suffix(".pdf")
PAGES = BASE / "paginas.json"
ENTRIES = BASE / "estructura.json"
FINAL_DIR = Path("/home/adalit/Descargas")


def run(command: list[str], log_name: str) -> None:
    result = subprocess.run(command, text=True, capture_output=True, timeout=240)
    (BASE / log_name).write_text(result.stdout + result.stderr, encoding="utf-8")
    if result.returncode:
        raise RuntimeError(f"Fallo ({result.returncode}): {' '.join(command)}\n{result.stdout}{result.stderr}")


def norm(text: str) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"\s+", " ", text.replace("–", "-").replace("—", "-")).strip().lower()


def extract_pages(pdf_path: Path) -> dict[str, int]:
    entries = json.loads(ENTRIES.read_text(encoding="utf-8"))
    reader = PdfReader(pdf_path)
    body = []
    for physical, page in enumerate(reader.pages, 1):
        text = page.extract_text() or ""
        matches = re.findall(r"Página\s+(\d+)", text)
        if matches:
            body.append((int(matches[-1]), norm(text), physical))
    if not body:
        raise RuntimeError("No se detectó numeración 'Página N' en el cuerpo del PDF")
    result: dict[str, int] = {}
    missing = []
    for entry in entries:
        if entry["kind"] == "figure":
            needle = f"Figura {entry['key'][1:]}. {entry['title']}"
        elif entry["kind"] == "table":
            needle = f"Tabla {entry['key'][1:]}. {entry['title']}"
        else:
            needle = entry["title"]
        target = norm(needle)
        found = next((number for number, text, _ in body if target in text), None)
        if found is None:
            missing.append(f"{entry['key']}: {needle}")
        else:
            result[entry["key"]] = found
    if missing:
        raise RuntimeError("Entradas sin página detectada:\n" + "\n".join(missing))
    return result


def convert_to_pdf() -> None:
    profile = Path("/tmp/lo_sic_ml_informe_mejorado")
    run([
        "libreoffice", "--headless", f"-env:UserInstallation=file://{profile}",
        "--convert-to", "pdf", "--outdir", str(BASE), str(DOCX),
    ], "libreoffice.log")
    if not PDF.exists() or PDF.stat().st_size < 50_000:
        raise RuntimeError("LibreOffice no generó un PDF válido")


def validate() -> dict:
    doc = Document(DOCX)
    entries = json.loads(ENTRIES.read_text(encoding="utf-8"))
    index_lines = [p.text for p in doc.paragraphs if p.style.name == "IndexEntry"]
    bad_index = [line for line in index_lines if not re.search(r"\t\d+$", line)]
    figures = [e for e in entries if e["kind"] == "figure"]
    tables = [e for e in entries if e["kind"] == "table"]
    text = "\n".join(page.extract_text() or "" for page in PdfReader(PDF).pages)
    forbidden = [
        "Autores. (", "estudiante )", "seguritar", "antnisi_contetito",
        "infraestructure", "Las imágenes se insertarán", "cinco fases secuenciales",
        ".2.10", "Carlos Daniel Meave", "Next.js Supabase", "Elasticsearch Kibana",
        "Git GitHub", "red virtualizada red IoT",
    ]
    found_forbidden = [value for value in forbidden if value in text]
    required = [
        "Adalit Ticona Torrez", "Ingeniería de Software", "Hilaria Adima Vasquez Duran",
        "Antecedentes regionales", "Nivel macro", "Nivel meso", "Nivel micro",
        "COCOMO II", "23,38", "ISO/IEC 25010", "Ley N.º 164", "artículo 130",
        "Anexo A", "Anexo B", "Chelloug", "Amirkhanova", "Ghalechyan",
    ]
    missing_required = [value for value in required if value not in text]
    report = {
        "docx": str(DOCX), "pdf": str(PDF), "pdf_pages": len(PdfReader(PDF).pages),
        "index_entries": len(index_lines), "index_lines_without_page": bad_index,
        "figures": len(figures), "tables": len(tables), "docx_inline_shapes": len(doc.inline_shapes),
        "forbidden_found": found_forbidden, "required_missing": missing_required,
        "numbered_index_pages": len(json.loads(PAGES.read_text(encoding="utf-8"))),
    }
    report["passed"] = not (bad_index or found_forbidden or missing_required) and len(figures) == 22
    (BASE / "reporte_validacion.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    if not report["passed"]:
        raise RuntimeError("Validación fallida: " + json.dumps(report, ensure_ascii=False))
    return report


def main() -> None:
    run([sys.executable, str(BASE / "generar_figuras.py")], "figuras.log")
    pages = json.loads(PAGES.read_text(encoding="utf-8")) if PAGES.exists() else {}
    stable = False
    for pass_number in range(1, 5):
        run([sys.executable, str(BASE / "generar_informe.py"), str(PAGES), str(DOCX)], f"generacion_{pass_number}.log")
        convert_to_pdf()
        actual = extract_pages(PDF)
        if actual == pages:
            stable = True
            break
        pages = actual
        PAGES.write_text(json.dumps(pages, ensure_ascii=False, indent=2), encoding="utf-8")
    if not stable:
        raise RuntimeError("Los índices no se estabilizaron después de cuatro pasadas")
    report = validate()
    for source in (DOCX, PDF):
        shutil.copy2(source, FINAL_DIR / source.name)
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
