import pytest

from analyze_email import InvalidEmailError, analyze_email, auth_risk, email_verdict
from conftest import SAMPLES
from events import build_event, severity_for


def test_phishing_sample_is_phish():
    r = analyze_email(SAMPLES / "phish_paypal.eml")
    assert r["verdict"] == "phish"
    assert r["score"] >= 0.7
    assert r["authentication"]["dmarc"] == "fail"
    assert r["authentication"]["spf"] == "fail"  # softfail cuenta como fallo
    assert r["url_stats"]["phish"] >= 1
    assert any(u["blocklist_match"] == "secure-update.net" for u in r["urls"])
    assert r["urls"] == sorted(r["urls"], key=lambda u: u["score"] or 0, reverse=True)


def test_legit_sample_is_clean():
    r = analyze_email(SAMPLES / "legit_newsletter.eml")
    assert r["verdict"] == "clean"
    assert {r["authentication"][m] for m in ("spf", "dkim", "dmarc")} == {"pass"}
    assert r["url_stats"]["total"] == 3
    assert r["url_stats"]["phish"] == 0


def test_no_links_is_clean():
    r = analyze_email((SAMPLES / "plain_no_links.eml").read_bytes())
    assert r["verdict"] == "clean" and r["urls"] == [] and r["score"] == 0


def test_auth_failures_alone_are_only_suspicious():
    eml = (
        b"From: CEO <ceo@empresa.com>\nReply-To: ceo.urgente@gmail.com\nTo: x@empresa.com\n"
        b"Subject: Transferencia urgente\n"
        b"Authentication-Results: mx; spf=fail smtp.mailfrom=empresa.com; dkim=fail; dmarc=fail\n"
        b"Content-Type: text/plain\n\nNecesito una transferencia hoy.\n"
    )
    r = analyze_email(eml)
    assert r["verdict"] == "suspicious"
    assert r["score"] == 0.65


def test_invalid_inputs():
    with pytest.raises(InvalidEmailError):
        analyze_email((SAMPLES / "invalid.eml").read_bytes())
    with pytest.raises(InvalidEmailError):
        analyze_email(b"   ")


def test_scoring_helpers():
    assert email_verdict(0.7) == "phish" and email_verdict(0.4) == "suspicious" and email_verdict(0.39) == "clean"
    assert auth_risk({"spf": "pass", "dkim": "pass", "dmarc": "pass"}) == 0
    assert severity_for(0.95) == "critica" and severity_for(0.8) == "alta"
    assert severity_for(0.6) == "media" and severity_for(0.45) == "baja"


def test_event_shape():
    r = analyze_email(SAMPLES / "phish_paypal.eml")
    ev = build_event(r)
    assert ev["schema"] == "sicml.event.v1"
    assert ev["module"] == "phishing" and ev["attack_type"] == "phish_email"
    assert ev["source"] == "email_analysis" and ev["score"] == r["score"]
    assert ev["severity"] in {"critica", "alta", "media", "baja"}
    assert "dmarc" in ev["raw"]["auth_failures"]
    assert ev["raw"]["dangerous_urls"]
