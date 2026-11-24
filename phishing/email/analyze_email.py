"""Orquestador del análisis de un correo .eml.

Flujo:
  1. Cabeceras: SPF / DKIM / DMARC + coherencia From / Return-Path / Reply-To
     (`check_headers.analyze_headers`).
  2. URLs del cuerpo (`extract_urls.extract_urls`).
  3. Cada URL pasa por el clasificador existente (lista de dominios + modelo
     `models/url_clf.joblib` + reglas) vía `url_scoring.score_url`.
  4. Score global y veredicto: clean | suspicious | phish.

    python phishing/email/analyze_email.py --eml correo.eml

Cálculo del score global (0–1):
  - Score de cada URL = score del clasificador, +0.25 si el texto visible del
    enlace muestra otro dominio y +0.20 si venía ofuscada (hxxp, [.]…), tope 1.
  - url_max = máximo score de URL (0 si no hay URLs).
  - auth_risk = DMARC fail 0.45 + SPF fail 0.25 + DKIM fail 0.25
    + Reply-To de otro dominio 0.20 + Return-Path de otro dominio 0.10,
    con tope 0.65 (solo cabeceras nunca llegan a "phish").
  - global = max(url_max, auth_risk); si url_max ≥ 0.4 y auth_risk ≥ 0.25 se
    suma +0.15 (URL dudosa + remitente no autenticado se refuerzan).
  - Veredicto: phish ≥ 0.7 · suspicious ≥ 0.4 · clean < 0.4.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import uuid
from datetime import datetime, timezone
from email import policy
from email.message import Message
from email.parser import BytesParser
from pathlib import Path
from typing import Any

_HERE = Path(__file__).resolve().parent
# `phishing/email` no puede importarse como paquete `email` (choca con la stdlib):
# se añaden los directorios al path y se importan los módulos por nombre.
for _p in (_HERE, _HERE.parent):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from check_headers import analyze_headers  # noqa: E402
from extract_urls import MAX_URLS, extract_urls  # noqa: E402
from url_scoring import PHISH_THRESHOLD, SUSPICIOUS_THRESHOLD, score_url  # noqa: E402

MISMATCH_BONUS = 0.25
OBFUSCATION_BONUS = 0.20
AUTH_WEIGHTS = {"dmarc": 0.45, "spf": 0.25, "dkim": 0.25}
REPLY_TO_MISMATCH = 0.20
RETURN_PATH_MISMATCH = 0.10
AUTH_CAP = 0.65
COMBO_BONUS = 0.15


class InvalidEmailError(ValueError):
    """El contenido no parece un correo .eml analizable."""


def _load(source: bytes | str | Path) -> bytes:
    if isinstance(source, (bytes, bytearray)):
        return bytes(source)
    path = Path(source)
    if not path.is_file():
        raise InvalidEmailError(f"No existe el archivo: {path}")
    return path.read_bytes()


def parse_message(data: bytes) -> Message:
    if not data or not data.strip():
        raise InvalidEmailError("El archivo está vacío.")
    msg = BytesParser(policy=policy.default).parsebytes(data)
    if not any(msg.get(h) for h in ("From", "To", "Subject", "Date", "Message-ID", "Received")):
        raise InvalidEmailError("No parece un correo .eml: no tiene cabeceras From/To/Subject/Date.")
    return msg


def email_verdict(score: float) -> str:
    if score >= PHISH_THRESHOLD:
        return "phish"
    if score >= SUSPICIOUS_THRESHOLD:
        return "suspicious"
    return "clean"


def auth_risk(auth: dict[str, Any]) -> float:
    risk = sum(w for mech, w in AUTH_WEIGHTS.items() if auth.get(mech) == "fail")
    if auth.get("reply_to_domain") and auth.get("from_domain") and auth["reply_to_domain"] != auth["from_domain"]:
        risk += REPLY_TO_MISMATCH
    if auth.get("return_path_domain") and auth.get("from_domain") and auth["return_path_domain"] != auth["from_domain"]:
        risk += RETURN_PATH_MISMATCH
    return round(min(risk, AUTH_CAP), 4)


def _score_one(item: dict[str, Any]) -> dict[str, Any]:
    res = score_url(item["url"])
    base = res["score"]
    score = float(base) if base is not None else 0.0
    extra: list[str] = []
    if item.get("text_mismatch"):
        score += MISMATCH_BONUS
        extra.append("El texto visible del enlace muestra otro dominio distinto del destino real.")
    if item.get("obfuscated"):
        score += OBFUSCATION_BONUS
        extra.append("La URL venía ofuscada (hxxp, [.], (dot)…).")
    score = round(min(score, 1.0), 4)
    verdict = res["verdict"]
    if res["source"] != "blocklist" and (base is not None or extra):
        verdict = "phish" if score >= PHISH_THRESHOLD else ("suspicious" if score >= SUSPICIOUS_THRESHOLD else "legit")
    return {
        "url": item["url"],
        "verdict": verdict,
        "score": score if (base is not None or extra) else None,
        "classifier_score": base,
        "model_score": res["model_score"],
        "rule_score": res["rule_score"],
        "source": res["source"],
        "blocklist_match": res["blocklist_match"],
        "origins": item["origins"],
        "attributes": item["attributes"],
        "texts": item["texts"],
        "obfuscated": item["obfuscated"],
        "text_mismatch": item["text_mismatch"],
        "occurrences": item["occurrences"],
        "features": res["features"],
        "notes": extra + res["notes"],
    }


def _summary(verdict: str, score: float, auth: dict[str, Any], urls: list[dict[str, Any]]) -> tuple[str, list[str]]:
    reasons: list[str] = []
    for mech in ("spf", "dkim", "dmarc"):
        if auth.get(mech) == "fail":
            reasons.append(f"{mech.upper()} falla")
    reasons.extend(i for i in auth.get("issues", []) if "distinto" in i)
    bad = [u for u in urls if u["verdict"] == "phish"]
    sus = [u for u in urls if u["verdict"] == "suspicious"]
    if bad:
        reasons.append(f"{len(bad)} URL(s) clasificadas como phishing")
    if sus:
        reasons.append(f"{len(sus)} URL(s) sospechosas")
    if any(u["blocklist_match"] for u in urls):
        reasons.append("Dominio presente en la lista de phishing conocida")
    if any(u["text_mismatch"] for u in urls):
        reasons.append("Enlaces cuyo texto visible apunta a otro dominio")

    label = {"phish": "PHISHING", "suspicious": "SOSPECHOSO", "clean": "LIMPIO"}[verdict]
    auth_txt = " · ".join(f"{m.upper()} {auth.get(m, 'absent')}" for m in ("spf", "dkim", "dmarc"))
    head = f"Veredicto {label} (score {score:.2f}). {len(urls)} URL(s) analizadas; autenticación: {auth_txt}."
    if reasons:
        head += " Motivos: " + "; ".join(reasons) + "."
    elif verdict == "clean":
        head += " No se detectaron señales de riesgo relevantes."
    return head, reasons


def analyze_email(source: bytes | str | Path, *, request_id: str | None = None, max_urls: int = MAX_URLS) -> dict[str, Any]:
    """Analiza un .eml (bytes o ruta) y devuelve el resultado estructurado."""
    started = time.perf_counter()
    data = _load(source)
    msg = parse_message(data)

    auth = analyze_headers(msg)
    extracted = extract_urls(msg, max_urls=max_urls)
    urls = [_score_one(item) for item in extracted]

    url_max = max((u["score"] or 0.0 for u in urls), default=0.0)
    a_risk = auth_risk(auth)
    score = max(url_max, a_risk)
    if url_max >= SUSPICIOUS_THRESHOLD and a_risk >= 0.25:
        score = min(1.0, score + COMBO_BONUS)
    score = round(score, 4)
    verdict = email_verdict(score)
    summary, reasons = _summary(verdict, score, auth, urls)

    urls.sort(key=lambda u: u["score"] or 0.0, reverse=True)
    return {
        "request_id": request_id or uuid.uuid4().hex,
        "analyzed_at": datetime.now(timezone.utc).isoformat(),
        "duration_ms": round((time.perf_counter() - started) * 1000, 1),
        "email": {
            "from": auth.get("from"),
            "reply_to": auth.get("reply_to"),
            "subject": auth.get("subject"),
            "message_id": auth.get("message_id"),
            "date": auth.get("date"),
            "size_bytes": len(data),
        },
        "authentication": auth,
        "urls": urls,
        "url_stats": {
            "total": len(urls),
            "phish": sum(u["verdict"] == "phish" for u in urls),
            "suspicious": sum(u["verdict"] == "suspicious" for u in urls),
            "legit": sum(u["verdict"] == "legit" for u in urls),
            "truncated": len(extracted) >= max_urls,
        },
        "url_max_score": round(url_max, 4),
        "auth_risk": a_risk,
        "score": score,
        "verdict": verdict,
        "summary": summary,
        "reasons": reasons,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Analiza un correo .eml")
    parser.add_argument("--eml", required=True)
    parser.add_argument("--full", action="store_true", help="incluir features y notas de cada URL")
    args = parser.parse_args()
    result = analyze_email(args.eml)
    if not args.full:
        for u in result["urls"]:
            u.pop("features", None)
            u.pop("notes", None)
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
