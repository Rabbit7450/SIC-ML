"""Evento normalizado (dashboard/schemas/evento.schema.json) para correos analizados.

Se publica en:
- Elasticsearch, índice `sicml-events` (ELASTICSEARCH_URL, por defecto http://localhost:9200).
- PostgreSQL, tabla `alerts` (DATABASE_URL; requiere `psycopg`). Opcional: si no hay
  DATABASE_URL o psycopg no está instalado, se omite y se informa en la respuesta.

Ambos destinos son de "mejor esfuerzo": un fallo no invalida el análisis.
Desactivables con PHISHING_EVENTS_ES=0 / PHISHING_EVENTS_PG=0.
"""

from __future__ import annotations

import json
import os
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from typing import Any

ES_INDEX = "sicml-events"


def severity_for(score: float) -> str:
    if score >= 0.9:
        return "critica"
    if score >= 0.75:
        return "alta"
    if score >= 0.5:
        return "media"
    return "baja"


def _enabled(name: str) -> bool:
    return os.getenv(name, "1").strip().lower() not in ("0", "false", "no", "off")


def build_event(analysis: dict[str, Any]) -> dict[str, Any]:
    """Evento sicml.event.v1 a partir del resultado de `analyze_email`."""
    auth = analysis.get("authentication", {})
    dangerous = [
        {"url": u["url"], "score": u["score"], "verdict": u["verdict"], "blocklist_match": u.get("blocklist_match")}
        for u in analysis.get("urls", [])
        if u.get("verdict") in ("phish", "suspicious")
    ]
    raw = {
        "summary": analysis.get("summary"),
        "reasons": analysis.get("reasons", []),
        "dangerous_urls": dangerous[:50],
        "auth_failures": [m for m in ("spf", "dkim", "dmarc") if auth.get(m) == "fail"],
        "auth_issues": auth.get("issues", []),
        "url_stats": analysis.get("url_stats", {}),
    }
    email = analysis.get("email", {})
    return {
        "schema": "sicml.event.v1",
        "@timestamp": datetime.now(timezone.utc).isoformat(),
        "module": "phishing",
        "event_type": "email_analysis",
        "attack_type": "phish_email",
        "severity": severity_for(float(analysis.get("score") or 0.0)),
        "score": analysis.get("score"),
        "source": "email_analysis",
        "raw": raw,
        "payload": {
            "request_id": analysis.get("request_id"),
            "verdict": analysis.get("verdict"),
            "from": email.get("from"),
            "subject": email.get("subject"),
            "message_id": email.get("message_id"),
        },
    }


def _to_elasticsearch(event: dict[str, Any]) -> dict[str, Any]:
    if not _enabled("PHISHING_EVENTS_ES"):
        return {"indexed": False, "skipped": "PHISHING_EVENTS_ES=0"}
    try:
        from elasticsearch import Elasticsearch

        es = Elasticsearch(os.getenv("ELASTICSEARCH_URL", "http://localhost:9200"), request_timeout=3, max_retries=0)
        res = es.index(index=ES_INDEX, document=event)
        return {"indexed": True, "id": res.get("_id")}
    except Exception as exc:  # ES caído, sin librería, etc.
        return {"indexed": False, "error": str(exc)[:300]}


def _to_postgres(event: dict[str, Any]) -> dict[str, Any]:
    if not _enabled("PHISHING_EVENTS_PG"):
        return {"alert_id": None, "skipped": "PHISHING_EVENTS_PG=0"}
    dsn = os.getenv("PHISHING_DATABASE_URL") or os.getenv("DATABASE_URL")
    if not dsn:
        return {"alert_id": None, "skipped": "DATABASE_URL no definida"}
    try:
        import psycopg
    except ImportError:
        return {"alert_id": None, "skipped": "psycopg no instalado (pip install 'psycopg[binary]')"}
    subject = (event["payload"].get("subject") or "(sin asunto)")[:140]
    label = "Correo de phishing" if event["payload"].get("verdict") == "phish" else "Correo sospechoso"
    try:
        with psycopg.connect(dsn, connect_timeout=3) as conn:
            row = conn.execute(
                """
                INSERT INTO alerts (title, module, attack_type, severity, score, payload)
                VALUES (%s, 'phishing', 'phish_email', %s::alert_severity, %s, %s::jsonb)
                RETURNING id
                """,
                (f"{label}: {subject}", event["severity"], event["score"], json.dumps(event, default=str)),
            ).fetchone()
        return {"alert_id": str(row[0]) if row else None}
    except Exception as exc:
        return {"alert_id": None, "error": str(exc)[:300]}


def publish_event(event: dict[str, Any]) -> dict[str, Any]:
    """Publica en ambos destinos en paralelo (cada uno con su propio timeout)."""
    with ThreadPoolExecutor(max_workers=2) as pool:
        es = pool.submit(_to_elasticsearch, event)
        pg = pool.submit(_to_postgres, event)
        return {"elasticsearch": es.result(), "postgres": pg.result()}
