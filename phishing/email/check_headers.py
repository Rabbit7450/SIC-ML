"""Verifica presencia y resultado declarado de SPF, DKIM y DMARC en un .eml.

    python phishing/email/check_headers.py --eml correo.eml

`analyze_headers(msg)` es la función reutilizable (la usa `analyze_email.py`).
"""

from __future__ import annotations

import argparse
import json
import re
from email import policy
from email.message import EmailMessage, Message
from email.parser import BytesParser
from email.utils import getaddresses

# Resultados RFC 8601 que cuentan como fallo de autenticación.
_FAIL_VALUES = {"fail", "softfail", "permerror", "temperror"}


def _result(low: str, mech: str) -> str:
    m = re.search(rf"\b{mech}\s*=\s*([a-z]+)", low)
    if not m:
        return "absent"
    value = m.group(1)
    if value == "pass":
        return "pass"
    if value in _FAIL_VALUES:
        return "fail"
    return value  # none, neutral, policy…


def parse_auth(value: str) -> dict:
    low = (value or "").lower()
    return {mech: _result(low, mech) for mech in ("spf", "dkim", "dmarc")}


def _domain(header_value: str | None) -> str | None:
    if not header_value:
        return None
    addrs = getaddresses([str(header_value)])
    for _, addr in addrs:
        if "@" in addr:
            return addr.rsplit("@", 1)[1].strip(" >").lower() or None
    return None


def analyze_headers(msg: Message) -> dict:
    """Autenticación declarada (SPF/DKIM/DMARC) + coherencia de remitentes."""
    auth = str(msg.get("Authentication-Results", "") or msg.get("ARC-Authentication-Results", "") or "")
    results = parse_auth(auth)
    received_spf = msg.get("Received-SPF")
    if results["spf"] == "absent" and received_spf:
        first = str(received_spf).strip().split()[0].lower() if str(received_spf).strip() else ""
        results["spf"] = "pass" if first == "pass" else ("fail" if first in _FAIL_VALUES else results["spf"])

    from_domain = _domain(msg.get("From"))
    return_domain = _domain(msg.get("Return-Path"))
    reply_domain = _domain(msg.get("Reply-To"))

    issues: list[str] = []
    for mech in ("spf", "dkim", "dmarc"):
        if results[mech] == "fail":
            issues.append(f"{mech.upper()} falla")
    if from_domain and return_domain and from_domain != return_domain:
        issues.append(f"Return-Path ({return_domain}) distinto del From ({from_domain})")
    if from_domain and reply_domain and from_domain != reply_domain:
        issues.append(f"Reply-To ({reply_domain}) distinto del From ({from_domain})")

    return {
        "from": str(msg.get("From")) if msg.get("From") else None,
        "return_path": str(msg.get("Return-Path")) if msg.get("Return-Path") else None,
        "reply_to": str(msg.get("Reply-To")) if msg.get("Reply-To") else None,
        "subject": str(msg.get("Subject")) if msg.get("Subject") else None,
        "message_id": str(msg.get("Message-ID")) if msg.get("Message-ID") else None,
        "date": str(msg.get("Date")) if msg.get("Date") else None,
        "authentication_results": auth,
        **results,
        "has_dkim_signature": bool(msg.get("DKIM-Signature")),
        "received_spf": str(received_spf) if received_spf else None,
        "from_domain": from_domain,
        "return_path_domain": return_domain,
        "reply_to_domain": reply_domain,
        "issues": issues,
    }


def parse_eml(data: bytes) -> EmailMessage:
    return BytesParser(policy=policy.default).parsebytes(data)  # type: ignore[return-value]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--eml", required=True)
    args = parser.parse_args()
    with open(args.eml, "rb") as fh:
        msg = BytesParser(policy=policy.default).parse(fh)
    print(json.dumps(analyze_headers(msg), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
