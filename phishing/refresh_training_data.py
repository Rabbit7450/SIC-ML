"""Crea un conjunto reproducible de URLs recientes para el entrenamiento.

Descarga únicamente metadatos públicos: URLs verificadas de PhishTank y
dominios del ranking Tranco. No visita las URLs ni ejecuta contenido remoto.
"""

from __future__ import annotations

import argparse
import csv
import io
import os
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import Request, urlopen
from urllib.error import HTTPError

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "datasets" / "phishing" / "external_training.csv"
PHISHTANK_URL = "https://data.phishtank.com/data/online-valid.csv"
OPENPHISH_URL = "https://openphish.com/feed.txt"
TRANCO_URL = "https://tranco-list.eu/top-1m.csv.zip"
USER_AGENT = "SIC-ML-academic-lab/1.0 (phishing training refresh)"


def fetch(url: str) -> bytes:
    request = Request(url, headers={"User-Agent": USER_AGENT})
    with urlopen(request, timeout=45) as response:
        return response.read()


def host(value: str) -> str:
    parsed = urlparse(value if "://" in value else f"https://{value}")
    return (parsed.hostname or "").lower().removeprefix("www.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Actualiza URLs etiquetadas para el clasificador anti-phishing.")
    parser.add_argument("--per-class", type=int, default=15000, help="máximo de registros por etiqueta (por defecto: 15000)")
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args()
    if args.per_class < 100:
        parser.error("--per-class debe ser al menos 100")

    phishtank_key = os.getenv("PHISHTANK_APP_KEY", "").strip()
    phishtank_url = (
        f"https://data.phishtank.com/data/{phishtank_key}/online-valid.csv"
        if phishtank_key else PHISHTANK_URL
    )
    try:
        phish_rows = list(csv.DictReader(io.StringIO(fetch(phishtank_url).decode("utf-8-sig", errors="replace"))))
        phish_source = "phishtank_online_valid"
    except HTTPError as exc:
        if exc.code != 429:
            raise
        # PhishTank limita descargas sin clave. El feed alternativo es más
        # pequeño, pero mantiene el refresco útil y deja trazabilidad clara.
        print("PhishTank limitó la descarga (HTTP 429); se usa OpenPhish Community Feed.")
        phish_rows = [{"url": line.strip()} for line in fetch(OPENPHISH_URL).decode("utf-8", errors="replace").splitlines()]
        phish_source = "openphish_community"
    selected_phish: list[dict[str, str]] = []
    phish_hosts: set[str] = set()
    seen_urls: set[str] = set()
    for row in phish_rows:
        url = (row.get("url") or "").strip()
        key = url.lower()
        domain = host(url)
        if not url or not domain or key in seen_urls:
            continue
        seen_urls.add(key)
        phish_hosts.add(domain)
        selected_phish.append({"url": url, "label": "phish", "source": phish_source})
        if len(selected_phish) >= args.per_class:
            break

    archive = zipfile.ZipFile(io.BytesIO(fetch(TRANCO_URL)))
    name = next(item for item in archive.namelist() if item.endswith(".csv"))
    rows = csv.reader(io.TextIOWrapper(archive.open(name), encoding="utf-8"))
    selected_legit: list[dict[str, str]] = []
    for row in rows:
        if len(row) < 2:
            continue
        domain = host(row[1])
        if not domain or domain in phish_hosts:
            continue
        selected_legit.append({"url": f"https://{domain}/", "label": "legit", "source": "tranco_top_sites"})
        if len(selected_legit) >= args.per_class:
            break

    per_class = min(args.per_class, len(selected_phish), len(selected_legit))
    if per_class < 100:
        raise RuntimeError("Las fuentes no devolvieron al menos 100 registros por clase.")
    selected_phish = selected_phish[:per_class]
    selected_legit = selected_legit[:per_class]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    retrieved = datetime.now(timezone.utc).isoformat()
    with args.output.open("w", newline="", encoding="utf-8") as out:
        writer = csv.DictWriter(out, fieldnames=["url", "label", "source", "retrieved_at"])
        writer.writeheader()
        for row in [*selected_phish, *selected_legit]:
            writer.writerow({**row, "retrieved_at": retrieved})
    print(f"Escrito {args.output}: {len(selected_phish)} phishing + {len(selected_legit)} legítimas; obtenido {retrieved}")


if __name__ == "__main__":
    main()
