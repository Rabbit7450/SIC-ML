"""Servicio FastAPI anti-phishing: URLs (lista de dominios + modelo ML) y correos .eml.

No modifica ni reentrena el modelo: solo carga `models/url_clf.joblib` si existe.

    uvicorn api:app --app-dir phishing --port 8089
    # o: python phishing/api.py
"""

from __future__ import annotations

import asyncio
import base64
import binascii
import hmac
import json
import logging
import os
import sys
import time
import uuid
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))
sys.path.insert(0, str(_HERE / "email"))
import url_scoring  # noqa: E402
from analyze_email import InvalidEmailError, analyze_email  # noqa: E402
from events import build_event, publish_event  # noqa: E402
from url_scoring import (  # noqa: E402,F401  (re-exportados por compatibilidad)
    MODEL_PATH,
    PHISH_THRESHOLD,
    RULE_WEIGHTS,
    SUSPICIOUS_THRESHOLD,
    blocklist,
    load_model,
    rule_score,
    score_url,
    verdict_for,
)

load_dotenv()

EML_MAX_BYTES = int(os.getenv("PHISHING_EML_MAX_BYTES", str(10 * 1024 * 1024)))
ANALYSIS_TIMEOUT_S = float(os.getenv("PHISHING_EMAIL_TIMEOUT", "20"))
PUBLISH_TIMEOUT_S = 8.0

# Logging estructurado (una línea JSON por análisis) a stdout → logs/phishing.log.
log = logging.getLogger("sicml.phishing.email")
if not log.handlers:
    _h = logging.StreamHandler()
    _h.setFormatter(logging.Formatter("%(message)s"))
    log.addHandler(_h)
    log.setLevel(logging.INFO)
    log.propagate = False

app = FastAPI(title="SIC-ML anti-phishing", version="0.2.0")


def require_key(x_api_key: str | None = Header(default=None)) -> None:
    expected = os.getenv("PHISHING_API_KEY")
    if expected and not hmac.compare_digest(x_api_key or "", expected):
        raise HTTPException(status_code=401, detail="api key inválida")


class CheckRequest(BaseModel):
    url: str = Field(min_length=3, max_length=2048)


class CheckResponse(BaseModel):
    url: str
    verdict: Literal["phish", "suspicious", "legit", "unknown"]
    score: float | None
    source: Literal["blocklist", "model", "neural_ensemble", "rules", "none"]
    blocklist_match: str | None
    model_score: float | None
    neural_score: float | None = None
    neural_ensemble_enabled: bool = False
    rule_score: float | None
    features: dict[str, float]
    notes: list[str]


@app.get("/health")
def health() -> dict:
    return {
        "ok": True,
        "model_loaded": url_scoring.model_loaded(),
        "neural_model_loaded": url_scoring.neural_model_loaded(),
        "neural_ensemble_enabled": url_scoring.neural_ensemble_enabled(),
        "blocklist_domains": len(blocklist),
        "eml_max_bytes": EML_MAX_BYTES,
    }


@app.post("/check-url", response_model=CheckResponse, dependencies=[Depends(require_key)])
def check_url(body: CheckRequest) -> CheckResponse:
    return CheckResponse(**score_url(body.url))


# ---------------------------------------------------------------- correo .eml


def _log(request_id: str, started: float, status: int, **extra) -> None:
    log.info(
        json.dumps(
            {
                "event": "email_analysis",
                "request_id": request_id,
                "status": status,
                "duration_ms": round((time.perf_counter() - started) * 1000, 1),
                **extra,
            },
            ensure_ascii=False,
        )
    )


def _error(request_id: str, started: float, status: int, detail: str) -> JSONResponse:
    _log(request_id, started, status, error=detail)
    return JSONResponse(
        status_code=status,
        content={"detail": detail, "request_id": request_id},
        headers={"X-Request-ID": request_id},
    )


def _too_big(n: int) -> str:
    return f"El correo supera el límite de {EML_MAX_BYTES // (1024 * 1024)} MB ({n} bytes)."


async def _read_eml(request: Request) -> bytes:
    """Lee el .eml desde multipart (campo `file`) o JSON ({"eml_base64": "..."}).

    Lanza HTTPException con el código adecuado (400/413/415).
    """
    declared = request.headers.get("content-length")
    # Margen para la sobrecarga de multipart/base64 (~4/3).
    if declared and declared.isdigit() and int(declared) > EML_MAX_BYTES * 4 // 3 + 64 * 1024:
        raise HTTPException(status_code=413, detail=_too_big(int(declared)))

    ctype = (request.headers.get("content-type") or "").lower()
    if ctype.startswith("multipart/form-data"):
        try:
            form = await request.form(max_files=1, max_fields=5)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"multipart inválido: {exc}") from exc
        upload = form.get("file")
        if upload is None or isinstance(upload, str):
            raise HTTPException(status_code=400, detail="Falta el archivo en el campo 'file'.")
        name = (upload.filename or "").lower()
        if name and not name.endswith((".eml", ".txt", ".msg")) and "message/rfc822" not in (upload.content_type or ""):
            raise HTTPException(status_code=415, detail="Sube un archivo .eml (message/rfc822).")
        if name.endswith(".msg"):
            raise HTTPException(status_code=415, detail="Formato .msg de Outlook no soportado: expórtalo como .eml.")
        data = await upload.read(EML_MAX_BYTES + 1)
    elif ctype.startswith("application/json"):
        try:
            body = await request.json()
        except Exception as exc:
            raise HTTPException(status_code=400, detail="JSON inválido.") from exc
        b64 = body.get("eml_base64") if isinstance(body, dict) else None
        if not isinstance(b64, str) or not b64.strip():
            raise HTTPException(status_code=400, detail="Falta 'eml_base64' con el contenido del .eml en base64.")
        if len(b64) > (EML_MAX_BYTES + 2) * 4 // 3 + 4:
            raise HTTPException(status_code=413, detail=_too_big(len(b64) * 3 // 4))
        try:
            data = base64.b64decode(b64.strip(), validate=False)
        except (binascii.Error, ValueError) as exc:
            raise HTTPException(status_code=400, detail="'eml_base64' no es base64 válido.") from exc
    else:
        raise HTTPException(
            status_code=415,
            detail="Usa multipart/form-data (campo 'file') o application/json ({'eml_base64': ...}).",
        )

    if len(data) > EML_MAX_BYTES:
        raise HTTPException(status_code=413, detail=_too_big(len(data)))
    if not data.strip():
        raise HTTPException(status_code=400, detail="El archivo está vacío.")
    return data


_EML_OPENAPI = {
    "requestBody": {
        "required": True,
        "content": {
            "multipart/form-data": {
                "schema": {"type": "object", "properties": {"file": {"type": "string", "format": "binary"}}, "required": ["file"]}
            },
            "application/json": {
                "schema": {"type": "object", "properties": {"eml_base64": {"type": "string"}}, "required": ["eml_base64"]}
            },
        },
    }
}


@app.post("/analyze-email", dependencies=[Depends(require_key)], openapi_extra=_EML_OPENAPI)
async def analyze_email_endpoint(
    request: Request,
    publish: bool = True,
    x_request_id: str | None = Header(default=None),
) -> JSONResponse:
    """Analiza un .eml: cabeceras + URLs del cuerpo + score/veredicto global.

    Si el veredicto es `suspicious` o `phish` (y `publish=true`), publica el
    evento normalizado en Elasticsearch (`sicml-events`) y en PostgreSQL (`alerts`).
    """
    request_id = (x_request_id or "").strip()[:64] or uuid.uuid4().hex
    started = time.perf_counter()

    try:
        data = await _read_eml(request)
    except HTTPException as exc:
        return _error(request_id, started, exc.status_code, str(exc.detail))

    try:
        result = await asyncio.wait_for(
            run_in_threadpool(analyze_email, data, request_id=request_id),
            timeout=ANALYSIS_TIMEOUT_S,
        )
    except InvalidEmailError as exc:
        return _error(request_id, started, 422, str(exc))
    except asyncio.TimeoutError:
        return _error(request_id, started, 504, f"El análisis superó el tiempo máximo ({ANALYSIS_TIMEOUT_S:.0f} s).")
    except Exception as exc:  # error inesperado: no filtrar trazas al cliente
        log.exception("analyze-email falló")
        return _error(request_id, started, 500, f"Error interno al analizar el correo ({type(exc).__name__}).")

    event_info: dict = {"published": False, "event": None}
    if result["verdict"] in ("suspicious", "phish"):
        event = build_event(result)
        event_info["event"] = event
        if publish:
            try:
                destinations = await asyncio.wait_for(run_in_threadpool(publish_event, event), timeout=PUBLISH_TIMEOUT_S)
                event_info.update(published=True, **destinations)
            except asyncio.TimeoutError:
                event_info["error"] = "Tiempo agotado publicando el evento."
    result["event"] = event_info
    result["duration_ms"] = round((time.perf_counter() - started) * 1000, 1)

    _log(
        request_id,
        started,
        200,
        verdict=result["verdict"],
        score=result["score"],
        urls=result["url_stats"]["total"],
        size_bytes=result["email"]["size_bytes"],
        es_indexed=(event_info.get("elasticsearch") or {}).get("indexed"),
        pg_alert_id=(event_info.get("postgres") or {}).get("alert_id"),
    )
    return JSONResponse(content=result, headers={"X-Request-ID": request_id})


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        app,
        host=os.getenv("PHISHING_API_HOST", "127.0.0.1"),
        port=int(os.getenv("PHISHING_API_PORT", "8089")),
    )
