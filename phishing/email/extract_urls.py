"""Extracción de URLs de un correo .eml (cuerpos text/plain y text/html).

- Parsea con `email.parser.BytesParser(policy=policy.default)`.
- text/plain: expresión regular sobre el texto "desofuscado" (hxxp, [.], (dot)…).
- text/html: BeautifulSoup → atributos con URL (href, src, action…), meta refresh
  y URLs escritas en el texto visible.
- Normaliza (esquema/host en minúsculas, sin puerto por defecto ni fragmento)
  y deduplica, conservando metadatos: origen (plain/html), atributo, texto
  visible del enlace y si el texto visible apunta a otro dominio (señuelo).

    python phishing/email/extract_urls.py --eml correo.eml
"""

from __future__ import annotations

import argparse
import html
import json
import re
from email import policy
from email.message import Message
from email.parser import BytesParser
from typing import Any, Iterable
from urllib.parse import urlsplit, urlunsplit

from bs4 import BeautifulSoup

MAX_URLS = 300  # tope defensivo: correos con miles de enlaces

# Atributos HTML que pueden llevar una URL navegable o cargable.
URL_ATTRS = ("href", "src", "action", "formaction", "data-href", "data-url", "background", "poster", "cite", "srcset")
SKIP_SCHEMES = ("mailto:", "tel:", "cid:", "data:", "javascript:", "about:", "sms:", "#")

# Desofuscado ("defang" inverso) habitual en avisos de seguridad y campañas.
_REFANG = [
    (re.compile(r"\bhxxp(s?)\b", re.I), r"http\1"),
    (re.compile(r"\bhttp(s?)\[:\]//", re.I), r"http\1://"),
    (re.compile(r"\[\s*:\s*\]//"), "://"),
    (re.compile(r"\[://\]"), "://"),
    (re.compile(r"\s*[\[\(\{]\s*(?:\.|dot)\s*[\]\)\}]\s*", re.I), "."),
    (re.compile(r"\[\s*/\s*\]"), "/"),
]

# URL con esquema, o que empieza por www. (sin esquema).
_URL_RE = re.compile(
    r"""(?ix)
    \b(
        (?:https?|ftp)://[^\s<>"'`{}|\\^\[\]]+
      | www\.[a-z0-9-]+(?:\.[a-z0-9-]+)+[^\s<>"'`{}|\\^\[\]]*
    )
    """
)
_TRAILING = ".,;:!?'\")]}>»”’"
_HOSTISH_RE = re.compile(r"^(?:[a-z][a-z0-9+.-]*://)?(?:www\.)?([a-z0-9-]+(?:\.[a-z0-9-]+)+)(?:[:/?#]|$)", re.I)


def refang(text: str) -> str:
    out = text
    for pattern, repl in _REFANG:
        out = pattern.sub(repl, out)
    return out


def _strip_trailing(url: str) -> str:
    """Quita puntuación final que no forma parte de la URL (respeta paréntesis balanceados)."""
    while url and url[-1] in _TRAILING:
        if url[-1] == ")" and url.count("(") >= url.count(")"):
            break
        url = url[:-1]
    return url


def normalize_url(raw: str) -> str | None:
    """Normaliza una URL; None si no es una URL web absoluta válida."""
    url = html.unescape(raw).strip().strip("<>\"'")
    url = refang(url)
    url = re.sub(r"[\r\n\t]", "", url)
    url = _strip_trailing(url)
    if not url or url.lower().startswith(SKIP_SCHEMES):
        return None
    if url.startswith("//"):
        url = "http:" + url
    elif url.lower().startswith("www."):
        url = "http://" + url
    try:
        parts = urlsplit(url)
    except ValueError:
        return None
    scheme = parts.scheme.lower()
    if scheme not in ("http", "https", "ftp") or not parts.hostname:
        return None
    host = parts.hostname.lower().rstrip(".")
    try:
        port = parts.port
    except ValueError:
        return None
    netloc = host
    if parts.username:
        userinfo = parts.username + (f":{parts.password}" if parts.password else "")
        netloc = f"{userinfo}@{host}"
    if port and not ((scheme == "http" and port == 80) or (scheme == "https" and port == 443)):
        netloc = f"{netloc}:{port}"
    path = parts.path or "/"
    return urlunsplit((scheme, netloc, path, parts.query, ""))


def _host(url: str) -> str:
    try:
        return (urlsplit(url).hostname or "").lower()
    except ValueError:
        return ""


def _registrable(host: str) -> str:
    labels = [label for label in host.split(".") if label]
    return ".".join(labels[-2:]) if len(labels) >= 2 else host


def _text_points_elsewhere(text: str, url: str) -> bool:
    """True si el texto visible parece un dominio/URL distinto del destino real."""
    m = _HOSTISH_RE.match(refang(text.strip()))
    if not m:
        return False
    shown = m.group(1).lower()
    return _registrable(shown) != _registrable(_host(url))


def _decode_part(part: Message) -> str:
    try:
        content = part.get_content()  # type: ignore[attr-defined]
        if isinstance(content, str):
            return content
    except Exception:  # charset desconocido, codificación rota…
        pass
    payload = part.get_payload(decode=True) or b""
    if isinstance(payload, bytes):
        charset = part.get_content_charset() or "utf-8"
        try:
            return payload.decode(charset, errors="replace")
        except LookupError:
            return payload.decode("utf-8", errors="replace")
    return str(payload)


def iter_bodies(msg: Message) -> Iterable[tuple[str, str]]:
    """(tipo, contenido) de cada cuerpo text/plain o text/html que no sea adjunto."""
    for part in msg.walk():
        if part.is_multipart():
            continue
        ctype = part.get_content_type()
        if ctype not in ("text/plain", "text/html"):
            continue
        if (part.get_content_disposition() or "") == "attachment":
            continue
        yield ("html" if ctype == "text/html" else "plain"), _decode_part(part)


def _from_text(text: str) -> list[tuple[str, bool]]:
    """URLs encontradas en texto libre: (url_cruda, venía_ofuscada)."""
    found: list[tuple[str, bool]] = []
    clean = html.unescape(text)
    refanged = refang(clean)
    obfuscated_set = set()
    if refanged != clean:
        plain_hits = {m.group(1) for m in _URL_RE.finditer(clean)}
        obfuscated_set = {m.group(1) for m in _URL_RE.finditer(refanged)} - plain_hits
    for m in _URL_RE.finditer(refanged):
        found.append((m.group(1), m.group(1) in obfuscated_set))
    return found


def _from_html(markup: str) -> list[dict[str, Any]]:
    soup = BeautifulSoup(markup, "html.parser")
    hits: list[dict[str, Any]] = []
    for tag in soup.find_all(True):
        for attr in URL_ATTRS:
            value = tag.get(attr)
            if not value:
                continue
            values = value if isinstance(value, list) else [value]
            if attr == "srcset":
                values = [chunk.strip().split(" ")[0] for v in values for chunk in str(v).split(",")]
            for v in values:
                text = tag.get_text(" ", strip=True) if tag.name == "a" else ""
                hits.append({"raw": str(v), "attribute": attr, "text": text[:200] or None, "obfuscated": False})
        if tag.name == "meta" and str(tag.get("http-equiv", "")).lower() == "refresh":
            m = re.search(r"url\s*=\s*['\"]?([^'\";]+)", str(tag.get("content", "")), re.I)
            if m:
                hits.append({"raw": m.group(1), "attribute": "meta-refresh", "text": None, "obfuscated": False})
    for node in soup(["script", "style"]):
        node.decompose()
    for raw, obf in _from_text(soup.get_text(" ")):
        hits.append({"raw": raw, "attribute": "text", "text": None, "obfuscated": obf})
    return hits


def extract_urls(source: bytes | Message, max_urls: int = MAX_URLS) -> list[dict[str, Any]]:
    """Lista deduplicada de URLs con metadatos.

    Cada elemento: {url, origins: [plain|html], attributes: [...], texts: [...],
    obfuscated: bool, text_mismatch: bool, occurrences: int}
    """
    msg = BytesParser(policy=policy.default).parsebytes(source) if isinstance(source, bytes) else source
    merged: dict[str, dict[str, Any]] = {}

    def add(raw: str, origin: str, attribute: str, text: str | None, obfuscated: bool) -> None:
        url = normalize_url(raw)
        if not url:
            return
        if url not in merged:
            if len(merged) >= max_urls:
                return
            merged[url] = {
                "url": url,
                "origins": [],
                "attributes": [],
                "texts": [],
                "obfuscated": False,
                "text_mismatch": False,
                "occurrences": 0,
            }
        item = merged[url]
        item["occurrences"] += 1
        if origin not in item["origins"]:
            item["origins"].append(origin)
        if attribute not in item["attributes"]:
            item["attributes"].append(attribute)
        if text and text not in item["texts"] and len(item["texts"]) < 5:
            item["texts"].append(text)
            if _text_points_elsewhere(text, url):
                item["text_mismatch"] = True
        item["obfuscated"] = item["obfuscated"] or obfuscated

    for kind, body in iter_bodies(msg):
        if kind == "plain":
            for raw, obf in _from_text(body):
                add(raw, "plain", "text", None, obf)
        else:
            for hit in _from_html(body):
                add(hit["raw"], "html", hit["attribute"], hit["text"], hit["obfuscated"])

    return list(merged.values())


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--eml", required=True)
    args = parser.parse_args()
    with open(args.eml, "rb") as fh:
        data = fh.read()
    print(json.dumps(extract_urls(data), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
