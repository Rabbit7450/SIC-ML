import base64
import time

import pytest
from fastapi.testclient import TestClient

import api
from conftest import SAMPLES

client = TestClient(api.app)
PHISH = (SAMPLES / "phish_paypal.eml").read_bytes()
LEGIT = (SAMPLES / "legit_newsletter.eml").read_bytes()
INVALID = (SAMPLES / "invalid.eml").read_bytes()


def test_multipart_phish_builds_event():
    r = client.post("/analyze-email", files={"file": ("p.eml", PHISH, "message/rfc822")})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["verdict"] == "phish"
    assert r.headers["x-request-id"] == body["request_id"]
    ev = body["event"]
    assert ev["published"] is True and ev["event"]["attack_type"] == "phish_email"
    assert ev["elasticsearch"]["indexed"] is False  # desactivado en tests
    assert ev["postgres"]["alert_id"] is None


def test_json_base64_clean_has_no_event():
    r = client.post("/analyze-email", json={"eml_base64": base64.b64encode(LEGIT).decode()})
    assert r.status_code == 200
    assert r.json()["verdict"] == "clean"
    assert r.json()["event"] == {"published": False, "event": None}


def test_publish_false_skips_destinations():
    r = client.post("/analyze-email?publish=false", files={"file": ("p.eml", PHISH)})
    assert r.json()["event"]["published"] is False
    assert r.json()["event"]["event"] is not None


def test_request_id_is_propagated():
    r = client.post("/analyze-email", files={"file": ("p.eml", LEGIT)}, headers={"X-Request-ID": "abc123"})
    assert r.json()["request_id"] == "abc123"


@pytest.mark.parametrize(
    "kwargs,status",
    [
        ({"files": {"file": ("x.eml", INVALID)}}, 422),
        ({"files": {"file": ("x.eml", b"")}}, 400),
        ({"files": {"other": ("x.eml", PHISH)}}, 400),
        ({"files": {"file": ("x.pdf", PHISH, "application/pdf")}}, 415),
        ({"files": {"file": ("x.msg", PHISH)}}, 415),
        ({"json": {"eml_base64": "@@@no-base64@@@"}}, 422),
        ({"json": {"nada": 1}}, 400),
        ({"content": b"raw", "headers": {"content-type": "text/plain"}}, 415),
    ],
)
def test_bad_requests(kwargs, status):
    r = client.post("/analyze-email", **kwargs)
    assert r.status_code == status, r.text
    assert "detail" in r.json() and "request_id" in r.json()


def test_too_large(monkeypatch):
    monkeypatch.setattr(api, "EML_MAX_BYTES", 1000)
    r = client.post("/analyze-email", files={"file": ("big.eml", PHISH + b"x" * 5000)})
    assert r.status_code == 413


def test_timeout(monkeypatch):
    monkeypatch.setattr(api, "ANALYSIS_TIMEOUT_S", 0.05)
    monkeypatch.setattr(api, "analyze_email", lambda *a, **k: time.sleep(0.5))
    r = client.post("/analyze-email", files={"file": ("p.eml", PHISH)})
    assert r.status_code == 504


def test_api_key(monkeypatch):
    monkeypatch.setenv("PHISHING_API_KEY", "k")
    assert client.post("/analyze-email", files={"file": ("p.eml", PHISH)}).status_code == 401
    ok = client.post("/analyze-email", files={"file": ("p.eml", PHISH)}, headers={"x-api-key": "k"})
    assert ok.status_code == 200


def test_check_url_still_works():
    r = client.post("/check-url", json={"url": "http://paypa1.com/login"})
    assert r.status_code == 200 and r.json()["verdict"] == "phish"
