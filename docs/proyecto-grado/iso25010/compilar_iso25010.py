#!/usr/bin/env python3
"""Compila DOCX/PDF, estabiliza índices, valida contenido y copia la entrega."""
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
DOCX = BASE / "SIC-ML_Aplicacion_ISO_IEC_25010.docx"
PDF = DOCX.with_suffix(".pdf")
PAGES = BASE / "paginas.json"
ENTRIES = BASE / "estructura.json"
FINAL_DIR = Path("/home/adalit/Descargas")


def run(command: list[str], log: str, timeout: int = 240) -> None:
    result = subprocess.run(command, text=True, capture_output=True, timeout=timeout)
    (BASE / log).write_text(result.stdout + result.stderr, encoding="utf-8")
    if result.returncode:
        raise RuntimeError(f"Fallo {result.returncode}: {' '.join(command)}\n{result.stdout}{result.stderr}")


def norm(text: str) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"\s+", " ", text.replace("–", "-").replace("—", "-")).strip().lower()


def extract_pages(pdf: Path) -> dict[str, int]:
    entries = json.loads(ENTRIES.read_text(encoding="utf-8"))
    body = []
    for page in PdfReader(pdf).pages:
        text = page.extract_text() or ""
        match = re.findall(r"Página\s+(\d+)", text)
        if match:
            body.append((int(match[-1]), norm(text)))
    result, missing = {}, []
    for entry in entries:
        if entry["kind"] == "table":
            needle = f"Tabla {entry['key'][1:]}. {entry['title']}"
        else:
            needle = entry["title"]
        target = norm(needle)
        found = next((number for number, text in body if target in text), None)
        if found is None:
            missing.append(needle)
        else:
            result[entry["key"]] = found
    if missing:
        raise RuntimeError("Entradas sin página detectada:\n" + "\n".join(missing))
    return result


def convert() -> None:
    run(["libreoffice", "--headless", "-env:UserInstallation=file:///tmp/lo_sic_ml_iso25010", "--convert-to", "pdf", "--outdir", str(BASE), str(DOCX)], "libreoffice.log")
    if not PDF.exists() or PDF.stat().st_size < 50_000:
        raise RuntimeError("No se generó un PDF válido")


def validate() -> dict:
    doc = Document(DOCX)
    entries = json.loads(ENTRIES.read_text(encoding="utf-8"))
    index_lines = [p.text for p in doc.paragraphs if p.style.name == "IndexEntry"]
    bad_index = [line for line in index_lines if not re.search(r"\t\d+$", line)]
    reader = PdfReader(PDF)
    text = "\n".join(p.extract_text() or "" for p in reader.pages)
    text_normalized = re.sub(r"\s+", " ", text)
    required = [
        "Adalit Ticona Torrez", "ISO/IEC 25010:2023", "326,20", "279,60", "90,32 %",
        "Idoneidad funcional", "Eficiencia de desempeño", "Compatibilidad", "Capacidad de interacción",
        "Fiabilidad", "Seguridad", "Mantenibilidad", "Flexibilidad", "Protección", "29 superadas",
        "0,7442", "0,8108", "0,7353", "Anexo A", "Anexo B", "Anexo C", "Anexo D",
    ]
    required += [f"CP-CU{cu:02d}-{case:03d}" for cu in range(1, 10) for case in range(1, 4)]
    required += ["CP-CU10-001", "CP-CU10-002"]
    forbidden = ["PF (real)=", "Por lo tanto el sistema desarrollado tiene un   de funcionalidad", "verificar edición", "[SALTO]", "TODO", "Lorem ipsum"]
    report = {
        "docx": str(DOCX), "pdf": str(PDF), "pdf_pages": len(reader.pages),
        "docx_tables": len(doc.tables), "source_tables": sum(e["kind"] == "table" for e in entries),
        "headings": sum(e["kind"] == "heading" for e in entries),
        "index_entries": len(index_lines), "index_lines_without_page": bad_index,
        "required_missing": [x for x in required if x not in text_normalized],
        "forbidden_found": [x for x in forbidden if x in text],
        "numbered_entries": len(json.loads(PAGES.read_text(encoding="utf-8"))),
        "source_sha256": __import__("hashlib").sha256((BASE / "documento_fuente.md").read_bytes()).hexdigest(),
    }
    report["passed"] = not (bad_index or report["required_missing"] or report["forbidden_found"]) and report["source_tables"] >= 25 and report["pdf_pages"] >= 25
    (BASE / "reporte_validacion.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    if not report["passed"]:
        raise RuntimeError("Validación fallida: " + json.dumps(report, ensure_ascii=False))
    return report


def main() -> None:
    pages = json.loads(PAGES.read_text(encoding="utf-8")) if PAGES.exists() else {}
    stable = False
    for number in range(1, 5):
        run([sys.executable, str(BASE / "generar_iso25010.py"), str(PAGES), str(DOCX)], f"generacion_{number}.log")
        convert()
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
