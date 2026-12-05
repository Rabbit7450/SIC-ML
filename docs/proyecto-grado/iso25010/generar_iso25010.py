#!/usr/bin/env python3
"""Combina fuentes, valida datos y genera el DOCX ISO/IEC 25010."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

from docx import Document
from openpyxl import load_workbook

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[2]
DESCARGAS = Path("/home/adalit/Descargas")
SOURCE = BASE / "documento_fuente.md"
OUTPUT = BASE / "SIC-ML_Aplicacion_ISO_IEC_25010.docx"
sys.path.insert(0, str(BASE))
import maquetar_iso as layout  # noqa: E402


def assemble() -> str:
    parts = sorted((BASE / "secciones").glob("*.md"))
    if len(parts) != 12:
        raise RuntimeError(f"Se esperaban 12 secciones y hay {len(parts)}")
    text = "\n\n".join(p.read_text(encoding="utf-8").strip() for p in parts) + "\n"
    SOURCE.write_text(text, encoding="utf-8")
    return text


def fingerprint(path: Path, label: str) -> dict:
    return {
        "etiqueta": label,
        "archivo": path.name,
        "ruta": str(path),
        "bytes": path.stat().st_size,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
    }


def validate_sources(text: str) -> dict:
    sheet = DESCARGAS / "Pruebas_Caja_Negra_SIC-ML_Casos_de_Uso.xlsx"
    wb = load_workbook(sheet, read_only=True, data_only=True)
    rows = [r for r in wb.worksheets[0].iter_rows(min_row=2, values_only=True) if r[0]]
    ids = [r[0] for r in rows]
    states = [r[7] for r in rows]
    wb.close()
    if len(ids) != 29 or len(set(ids)) != 29 or set(states) != {"PENDIENTE"}:
        raise RuntimeError("La planilla ya no coincide con los 29 casos PENDIENTE analizados")
    missing = [value for value in ids if value not in text]
    if missing:
        raise RuntimeError(f"Casos ausentes del anexo: {missing}")
    metrics_path = ROOT / "docs/evidencia/nsl-kdd-red-neuronal/metrics.json"
    metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
    official = metrics["official_kddtest_plus"]
    if metrics["external_test"]["records"] != 22544:
        raise RuntimeError("El tamaño oficial del dataset cambió")
    expected = {"random_forest": 0.7442306769658878, "neural_net": 0.8107838695061169, "svm_linear": 0.7353448677890221}
    for name, value in expected.items():
        if official[name]["f1_attack"] != value:
            raise RuntimeError(f"Cambió F1 oficial de {name}")
    factors = [4, 5, 4, 4, 2, 5, 4, 5, 4, 5, 4, 3, 2, 4]
    ct = 13 * 4 + 8 * 5 + 9 * 4 + 7 * 10 + 5 * 7
    assert sum(factors) == 55 and ct == 233
    assert round(ct * (.85 + .01 * sum(factors)), 2) == 326.20
    assert round(ct * (.65 + .01 * sum(factors)), 2) == 279.60
    for required in ["326,20", "279,60", "90,32 %", "29 superadas", "0,8108", "ΣFi = 55"]:
        if required not in text:
            raise RuntimeError(f"Dato requerido ausente: {required}")
    files = [
        (DESCARGAS / "APLICACIÓN DE LA 25010.docx", "Plantilla base"),
        (sheet, "Planilla de 29 pruebas"),
        (DESCARGAS / "auditoria-sicml-2026-11-18.xlsx", "Bitácora de auditoría"),
        (metrics_path, "Métricas oficiales NSL-KDD"),
        (ROOT / "docs/evidencia/nsl-kdd-entrenamiento/metrics.json", "Métricas internas históricas"),
    ]
    report = {
        "fecha_evaluacion": "2026-11-24",
        "base_git": "849d50e78f5319ca915d1de70d4b965212fd4c7c",
        "casos_caja_negra": len(ids),
        "estados_caja_negra": {"PENDIENTE": len(ids)},
        "puntos_funcion": {"ct": ct, "suma_fi": sum(factors), "plantilla_085": 326.20, "tradicional_065": 279.60, "indice_plantilla_pct": 90.32258064516128},
        "verificaciones": {"pytest_phishing": "29 passed, 1 warning", "eslint_web": "0 errores, 1 advertencia", "build_web": "exitoso; 27/27 páginas procesadas"},
        "fuentes": [fingerprint(p, label) for p, label in files],
    }
    (BASE / "fuentes.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report


def main() -> None:
    pages_path = Path(sys.argv[1]) if len(sys.argv) > 1 else BASE / "paginas.json"
    output = Path(sys.argv[2]) if len(sys.argv) > 2 else OUTPUT
    text = assemble()
    validate_sources(text)
    blocks, entries = layout.base.parse_source()
    pages = json.loads(pages_path.read_text(encoding="utf-8")) if pages_path.exists() else {}
    layout.render(blocks, entries, pages, output)
    (BASE / "estructura.json").write_text(json.dumps([e.__dict__ for e in entries], ensure_ascii=False, indent=2), encoding="utf-8")
    doc = Document(output)
    print(f"DOCX: {output}\nSecciones: 12 · Bloques: {len(blocks)} · Tablas fuente: {sum(e.kind == 'table' for e in entries)} · Tablas DOCX: {len(doc.tables)}")


if __name__ == "__main__":
    main()
