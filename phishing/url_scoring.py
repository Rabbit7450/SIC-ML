"""Puntuación de URLs reutilizable (lista de dominios + modelo ML + reglas).

La usan `api.py` (POST /check-url) y el analizador de correos
(`email/analyze_email.py`). No reentrena nada: solo carga
`models/url_clf.joblib` si existe.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Literal

import joblib

sys.path.insert(0, str(Path(__file__).resolve().parent))
from blocklist import Blocklist  # noqa: E402
from features.url_features import explain, extract  # noqa: E402

MODEL_PATH = Path(__file__).resolve().parent / "models" / "url_clf.joblib"
PHISH_THRESHOLD = 0.7
SUSPICIOUS_THRESHOLD = 0.4

Verdict = Literal["phish", "suspicious", "legit", "unknown"]
Source = Literal["blocklist", "model", "rules", "none"]

blocklist = Blocklist()
_model = None
_feature_order: list[str] = []


def load_model() -> bool:
    global _model, _feature_order
    if not MODEL_PATH.is_file():
        _model, _feature_order = None, []
        return False
    artifact = joblib.load(MODEL_PATH)
    _model = artifact["model"]
    _feature_order = list(artifact["features"])
    return True


def model_loaded() -> bool:
    return _model is not None


load_model()


def verdict_for(score: float) -> Literal["phish", "suspicious", "legit"]:
    if score >= PHISH_THRESHOLD:
        return "phish"
    if score >= SUSPICIOUS_THRESHOLD:
        return "suspicious"
    return "legit"


# Capa heurística determinista: suma de pesos por señal léxica fuerte.
# Se combina con el modelo: el score final es max(modelo, reglas).
RULE_WEIGHTS: dict[str, float] = {
    "typosquat": 0.55,
    "brand_mismatch": 0.50,
    "ip_in_host": 0.45,
    "at_symbol": 0.40,
    "userinfo": 0.40,
    "punycode": 0.30,
    "suspicious_tld": 0.30,
    "shortener": 0.25,
    "unusual_port": 0.20,
    "double_ext": 0.20,
    "hex_encoding": 0.15,
    "double_slash_path": 0.10,
}


def rule_score(feats: dict[str, float]) -> float:
    s = 0.0
    for key, weight in RULE_WEIGHTS.items():
        if feats.get(key):
            s += weight
    hyph = feats.get("hyphens_registrable", 0)
    if hyph >= 2:
        s += 0.20
    elif hyph == 1 and (feats.get("brand_mismatch") or feats.get("typosquat")):
        s += 0.15
    if feats.get("subdomains", 0) >= 3:
        s += 0.15
    words = feats.get("suspicious_words", 0)
    if words >= 2:
        s += 0.15
    elif words == 1:
        s += 0.05
    if feats.get("brand_in_path") and not feats.get("brand_in_registrable"):
        s += 0.30
    if not feats.get("https"):
        s += 0.10
    if feats.get("host_entropy", 0) >= 3.8:
        s += 0.15
    if feats.get("longest_label", 0) >= 20:
        s += 0.10
    return min(s, 1.0)


def score_url(url: str) -> dict[str, Any]:
    """Puntúa una URL. Devuelve el mismo contenido que la respuesta de /check-url."""
    url = url.strip()
    feats = extract(url)
    notes: list[str] = []
    # Explicación minuciosa (letra a letra) de las señales detectadas.
    notes.extend(explain(url))

    model_score: float | None = None
    if _model is not None:
        vec = [[float(feats[k]) for k in _feature_order]]
        model_score = float(_model.predict_proba(vec)[0][1])
    else:
        notes.append("Modelo no cargado: ejecuta `python phishing/train.py`.")

    match = blocklist.lookup(url)
    if len(blocklist) == 0:
        notes.append("Lista vacía: ejecuta `python phishing/blocklist.py --refresh`.")

    rules = rule_score(feats)
    if rules >= PHISH_THRESHOLD:
        notes.append(f"Reglas heurísticas alcanzaron {rules:.2f} (≥ {PHISH_THRESHOLD}).")

    verdict: Verdict
    source: Source
    score: float | None
    if match:
        verdict, score, source = "phish", 1.0, "blocklist"
        notes.append(f"Dominio presente en la lista de phishing: {match}.")
    else:
        candidates = [s for s in (model_score, rules) if s is not None]
        if candidates:
            combined = max(candidates)
            source = "model" if (model_score or 0) >= rules else "rules"
            verdict, score = verdict_for(combined), combined
        else:
            verdict, score, source = "unknown", None, "none"

    return {
        "url": url,
        "verdict": verdict,
        "score": score,
        "source": source,
        "blocklist_match": match,
        "model_score": model_score,
        "rule_score": rules,
        "features": {k: float(v) for k, v in feats.items()},
        "notes": notes,
    }
