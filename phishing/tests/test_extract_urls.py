from conftest import SAMPLES
from extract_urls import extract_urls, normalize_url, refang


def _eml(body: str, ctype: str = "text/plain") -> bytes:
    return (
        "From: a@example.org\nTo: b@example.org\nSubject: t\n"
        f"Content-Type: {ctype}; charset=utf-8\n\n{body}\n"
    ).encode()


def test_refang_variants():
    assert refang("hxxps://evil[.]com/x") == "https://evil.com/x"
    assert refang("hxxp://a(.)b{.}c") == "http://a.b.c"
    assert refang("http[:]//x[dot]com") == "http://x.com"


def test_normalize():
    assert normalize_url("HTTPS://Example.COM:443/a#frag") == "https://example.com/a"
    assert normalize_url("http://example.com:80") == "http://example.com/"
    assert normalize_url("www.example.com/path).") == "http://www.example.com/path"
    assert normalize_url("http://x.com/a_(b)") == "http://x.com/a_(b)"
    assert normalize_url("mailto:a@b.com") is None
    assert normalize_url("javascript:alert(1)") is None
    assert normalize_url("/relative/path") is None


def test_plain_text_dedup_and_obfuscation():
    urls = extract_urls(_eml("Ve a https://a.com/x, o https://a.com/x. Y hxxp://b[.]net/login"))
    by = {u["url"]: u for u in urls}
    assert set(by) == {"https://a.com/x", "http://b.net/login"}
    assert by["https://a.com/x"]["occurrences"] == 2
    assert by["http://b.net/login"]["obfuscated"] is True
    assert by["https://a.com/x"]["origins"] == ["plain"]


def test_html_attributes_entities_and_mismatch():
    html = (
        '<a href="http://evil.top/l?a=1&amp;b=2">https://www.bank.com</a>'
        '<a href="https://bank.com/ok">bank.com</a>'
        '<img src="https://cdn.example.com/i.png">'
        '<form action="https://collect.evil.top/post"></form>'
        '<meta http-equiv="refresh" content="0; url=https://redir.example.net/">'
        '<script>var u="https://ignored.example/"</script>'
    )
    urls = {u["url"]: u for u in extract_urls(_eml(html, "text/html"))}
    assert "http://evil.top/l?a=1&b=2" in urls
    assert urls["http://evil.top/l?a=1&b=2"]["text_mismatch"] is True
    assert urls["http://evil.top/l?a=1&b=2"]["texts"] == ["https://www.bank.com"]
    assert urls["https://bank.com/ok"]["text_mismatch"] is False
    assert "https://cdn.example.com/i.png" in urls
    assert "https://collect.evil.top/post" in urls
    assert "https://redir.example.net/" in urls
    assert "https://ignored.example/" not in urls
    assert all(u["origins"] == ["html"] for u in urls.values())


def test_sample_phish_multipart_encodings():
    urls = {u["url"]: u for u in extract_urls((SAMPLES / "phish_paypal.eml").read_bytes())}
    # quoted-printable (salto suave + =3D) y base64 decodificados
    assert "https://paypal.com.secure-update.net/login?id=77" in urls
    assert "http://185.234.10.10:8080/verify.php" in urls


def test_max_urls_cap():
    body = " ".join(f"https://h{i}.example.com/" for i in range(50))
    assert len(extract_urls(_eml(body), max_urls=10)) == 10
