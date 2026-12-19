"""Entrena un clasificador de URLs. Objetivo: F1 ≥ 0.90 en el set de laboratorio."""

from __future__ import annotations

import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, f1_score
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from features.url_features import FEATURE_ORDER, extract

ROOT = Path(__file__).resolve().parent
DATA_FILES = [
    ROOT / "sample_urls.csv",
    ROOT / "sample_urls_generated.csv",
    ROOT.parents[0] / "datasets" / "phishing" / "external_training.csv",
]
ART = ROOT / "models"


def vector(url: str) -> list[float]:
    feats = extract(url)
    return [float(feats[k]) for k in FEATURE_ORDER]


def main() -> None:
    # Dataset de laboratorio + dataset sintético generado (gen_dataset.py).
    df = pd.concat([pd.read_csv(p) for p in DATA_FILES if p.exists()], ignore_index=True)
    print(f"Entrenando con {len(df)} URLs ({(df['label'] == 'phish').sum()} phish / {(df['label'] == 'legit').sum()} legit)")
    x = [vector(u) for u in df["url"]]
    y = df["label"].map({"legit": 0, "phish": 1}).values
    x_train, x_test, y_train, y_test = train_test_split(
        x, y, test_size=0.25, stratify=y, random_state=42
    )
    clf = RandomForestClassifier(n_estimators=300, random_state=42, class_weight="balanced")
    clf.fit(x_train, y_train)
    pred = clf.predict(x_test)
    f1 = float(f1_score(y_test, pred))

    # Segundo clasificador independiente para el ensamble opcional.  El
    # escalado es imprescindible para una MLP y se guarda junto al modelo.
    neural = Pipeline([
        ("scaler", StandardScaler()),
        ("model", MLPClassifier(
            hidden_layer_sizes=(64, 32), activation="relu", solver="adam",
            alpha=1e-4, batch_size=64, learning_rate_init=1e-3,
            early_stopping=True, validation_fraction=0.15, n_iter_no_change=15,
            max_iter=400, random_state=42,
        )),
    ])
    neural.fit(x_train, y_train)
    neural_pred = neural.predict(x_test)
    neural_f1 = float(f1_score(y_test, neural_pred))
    ART.mkdir(exist_ok=True)
    joblib.dump({"model": clf, "features": FEATURE_ORDER}, ART / "url_clf.joblib")
    joblib.dump({"model": neural, "features": FEATURE_ORDER}, ART / "url_mlp.joblib")
    report = classification_report(y_test, pred, target_names=["legit", "phish"])
    neural_report = classification_report(y_test, neural_pred, target_names=["legit", "phish"])
    (ART / "metrics.json").write_text(
        json.dumps({
            "f1": f1, "meets_target": f1 >= 0.90, "report": report,
            "neural_network": {
                "algorithm": "MLPClassifier", "hidden_layers": [64, 32],
                "f1": neural_f1, "report": neural_report,
            },
        }, indent=2),
        encoding="utf-8",
    )
    print(report)
    print("F1", f1, "objetivo 0.90", f1 >= 0.90)
    print(neural_report)
    print("F1 MLP", neural_f1, "(artefacto models/url_mlp.joblib)")


if __name__ == "__main__":
    main()
