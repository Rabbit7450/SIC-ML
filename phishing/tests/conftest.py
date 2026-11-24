import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]  # phishing/
for p in (ROOT, ROOT / "email", Path(__file__).resolve().parent):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

# Los tests nunca publican en servicios reales.
os.environ["PHISHING_EVENTS_ES"] = "0"
os.environ["PHISHING_EVENTS_PG"] = "0"
os.environ.pop("PHISHING_API_KEY", None)

SAMPLES = Path(__file__).resolve().parent / "samples"
