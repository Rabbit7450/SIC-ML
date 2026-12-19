# Anti-phishing

- Features léxicas en `features/url_features.py`
- Entrenamiento: `python phishing/train.py` (objetivo F1 ≥ 0.90) → `models/url_clf.joblib` y `models/url_mlp.joblib`
- Lista de dominios conocidos: `python phishing/blocklist.py --refresh` (guarda en `datasets/phishing/phishing-domains-ACTIVE.txt`) y `--check URL`
- Puntuación de URLs reutilizable (lista + modelo + reglas): `url_scoring.py` (`score_url(url)`)
- API: `uvicorn api:app --app-dir phishing --port 8089` (o `python phishing/api.py`)
  - `GET /health` · `POST /check-url {"url": "..."}` · `POST /analyze-email` (ver abajo)
  - Cabecera opcional `x-api-key` si `PHISHING_API_KEY` está definida (aplica a `/check-url` y `/analyze-email`)
  - Veredicto de URL: `phish` si el dominio está en la lista; si no, `max(modelo, reglas)` → `phish` ≥ 0.7, `suspicious` ≥ 0.4, `legit` < 0.4

### MLP anti-phishing opcional

`train.py` entrena también una red neuronal **MLP** con capas ocultas 64 y 32 sobre las mismas
características léxicas de URL. El comportamiento existente se conserva por defecto: la blocklist,
el Random Forest y las reglas siguen determinando el veredicto. Para incluir la MLP en el ensamble
(máximo de las puntuaciones), define antes de iniciar la API:

```bash
export PHISHING_ENABLE_NEURAL_ENSEMBLE=1
python -m uvicorn api:app --app-dir phishing --port 8089
```

`GET /health` informa si el artefacto MLP está cargado y si el ensamble está activo. La respuesta de
`POST /check-url` añade `neural_score`; la fuente `neural_ensemble` indica que esa puntuación fue la mayor.

### Datos recientes para entrenamiento

Para actualizar el conjunto con URLs verificadas de PhishTank y candidatos legítimos del ranking Tranco:

```bash
python phishing/refresh_training_data.py
python phishing/train.py
```

El proceso no visita las URLs: descarga los listados públicos, crea
`datasets/phishing/external_training.csv` balanceado (15.000 por clase por defecto) e incluye la fuente y la
fecha de obtención. PhishTank requiere un User-Agent identificable y puede limitar descargas sin clave; si
responde HTTP 429 el script usa OpenPhish Community Feed y reduce el conjunto al tamaño disponible. Para usar
PhishTank con su cuota ampliada, exporta `PHISHTANK_APP_KEY` antes de ejecutar el script. Revisa los términos
de las fuentes antes de automatizar actualizaciones frecuentes. Tranco aporta dominios populares, no una garantía
absoluta de legitimidad; por ello el archivo registra su procedencia.
- Cabeceras de correo: `python phishing/email/check_headers.py --eml correo.eml`
- URLs de un correo: `python phishing/email/extract_urls.py --eml correo.eml`
- Análisis completo de un correo: `python phishing/email/analyze_email.py --eml correo.eml [--full]`

La app web (`sic-ml-web`) consume la API vía `POST /api/phishing` (URLs) y `POST /api/phishing/email` (correos) usando `PHISHING_API_URL`.

El CSV de ejemplo es de laboratorio. Sustituirlo por un dataset académico (p. ej. ISCX-URL2016 o PhishTank autorizado) para la memoria final.

## Análisis de correos `.eml`

```
phishing/email/check_headers.py   SPF / DKIM / DMARC + From vs Return-Path / Reply-To
phishing/email/extract_urls.py    URLs de text/plain y text/html (normalizadas y deduplicadas)
phishing/email/analyze_email.py   orquestador: analyze_email(bytes | ruta) → dict
phishing/events.py                evento sicml.event.v1 → Elasticsearch + PostgreSQL
```

> La carpeta se llama `email/`, igual que el módulo de la librería estándar, así que no se importa como
> paquete: `api.py` y los tests añaden `phishing/` y `phishing/email/` al `sys.path`.

### Extracción de URLs

- El mensaje se parsea con `BytesParser(policy=policy.default)`; se recorren las partes `text/plain` y `text/html`
  que no son adjuntos (quoted-printable y base64 se decodifican solos).
- **text/plain**: expresión regular para `http(s)://`, `ftp://` y `www.`; quita la puntuación del final
  (respetando paréntesis balanceados).
- **text/html** (BeautifulSoup): atributos `href`, `src`, `action`, `formaction`, `data-href`, `data-url`,
  `background`, `poster`, `cite`, `srcset`, `<meta http-equiv="refresh">` y URLs escritas en el texto visible.
  Se ignoran `<script>`/`<style>` y los esquemas `mailto:`, `tel:`, `cid:`, `data:`, `javascript:`.
- **Desofuscado**: `hxxp(s)`, `[.]`, `(.)`, `{.}`, `[dot]`, `[:]`, `[://]`, y entidades HTML (`&amp;`…).
- **Normalización**: esquema y host en minúsculas, sin puerto por defecto ni `#fragmento`, ruta mínima `/`.
- Cada URL devuelve `origins` (`plain`/`html`), `attributes`, `texts` (texto visible del enlace),
  `obfuscated`, `text_mismatch` (el texto visible muestra otro dominio: `<a href="evil.top">paypal.com</a>`)
  y `occurrences`. Máximo 300 URLs por correo (`url_stats.truncated`).

### Score y veredicto

| Paso | Regla |
| --- | --- |
| Score de cada URL | score del clasificador (`score_url`) **+0.25** si `text_mismatch`, **+0.20** si venía ofuscada (tope 1) |
| `url_max_score` | máximo score de las URLs (0 si no hay) |
| `auth_risk` | DMARC fail 0.45 + SPF fail 0.25 + DKIM fail 0.25 + Reply-To de otro dominio 0.20 + Return-Path de otro dominio 0.10, **tope 0.65** |
| Score global | `max(url_max, auth_risk)`; **+0.15** si `url_max ≥ 0.4` y `auth_risk ≥ 0.25` |
| Veredicto | `phish` ≥ 0.7 · `suspicious` ≥ 0.4 · `clean` < 0.4 |

SPF `softfail`, `permerror` y `temperror` cuentan como fallo. Las cabeceras por sí solas nunca dan `phish`
(como mucho `suspicious`): hace falta al menos una URL peligrosa.

### `POST /analyze-email`

Acepta **una** de estas dos formas:

```bash
# multipart/form-data, campo "file"
curl -F "file=@phishing/tests/samples/phish_paypal.eml" http://127.0.0.1:8089/analyze-email

# application/json con el .eml en base64
curl -H "Content-Type: application/json" \
     -d "{\"eml_base64\": \"$(base64 -w0 phishing/tests/samples/phish_paypal.eml)\"}" \
     http://127.0.0.1:8089/analyze-email
```

Parámetros opcionales: `?publish=false` (no publicar el evento) y cabecera `X-Request-ID` (si no, se genera;
se devuelve en el cuerpo y en la cabecera `X-Request-ID`).

Respuesta (resumida):

```json
{
  "request_id": "bf6cd4cbcaad4c30b5eb80fef2fd6d52",
  "analyzed_at": "2026-11-19T12:00:00+00:00",
  "duration_ms": 41.2,
  "email": { "from": "\"PayPal Service\" <service@paypal.com>", "subject": "Su cuenta ha sido limitada",
             "message_id": "<abc-999@mailer-x.top>", "size_bytes": 1324 },
  "authentication": { "spf": "fail", "dkim": "none", "dmarc": "fail", "has_dkim_signature": false,
                      "from_domain": "paypal.com", "reply_to_domain": "secure-login.net",
                      "issues": ["SPF falla", "DMARC falla", "Reply-To (secure-login.net) distinto del From (paypal.com)"] },
  "urls": [
    { "url": "http://paypal.com.secure-update.net/login?id=77&ref=mail", "verdict": "phish", "score": 1.0,
      "source": "blocklist", "blocklist_match": "secure-update.net", "origins": ["html"], "attributes": ["href"],
      "texts": ["https://www.paypal.com/login"], "text_mismatch": true, "obfuscated": false },
    { "url": "http://185.234.10.10:8080/verify.php", "verdict": "phish", "score": 0.99, "source": "model" }
  ],
  "url_stats": { "total": 5, "phish": 3, "suspicious": 0, "legit": 2, "truncated": false },
  "url_max_score": 1.0,
  "auth_risk": 0.65,
  "score": 1.0,
  "verdict": "phish",
  "summary": "Veredicto PHISHING (score 1.00). 5 URL(s) analizadas; autenticación: SPF fail · DKIM none · DMARC fail. Motivos: …",
  "reasons": ["SPF falla", "DMARC falla", "3 URL(s) clasificadas como phishing", "…"],
  "event": {
    "published": true,
    "event": { "schema": "sicml.event.v1", "attack_type": "phish_email", "severity": "critica", "…": "…" },
    "elasticsearch": { "indexed": true, "id": "…" },
    "postgres": { "alert_id": "6f0c…" }
  }
}
```

Cada URL incluye además `model_score`, `rule_score`, `classifier_score`, `features` y `notes`.

| Código | Cuándo |
| --- | --- |
| 200 | análisis correcto (también si Elasticsearch/PostgreSQL fallan: se informa en `event`) |
| 400 | multipart/JSON mal formado, falta `file`/`eml_base64`, archivo vacío |
| 401 | `x-api-key` incorrecta (si `PHISHING_API_KEY` está definida) |
| 413 | el correo supera `PHISHING_EML_MAX_BYTES` (10 MB por defecto) |
| 415 | `Content-Type` no soportado, extensión no `.eml`, o `.msg` de Outlook |
| 422 | el contenido no es un correo (sin cabeceras From/To/Subject/Date…) |
| 504 | el análisis superó `PHISHING_EMAIL_TIMEOUT` (20 s por defecto) |

Los errores devuelven `{"detail": "...", "request_id": "..."}`.

### Evento normalizado

Si el veredicto es `suspicious` o `phish` se construye un evento con el esquema
`dashboard/schemas/evento.schema.json`:

```json
{
  "schema": "sicml.event.v1",
  "@timestamp": "2026-11-19T12:00:00+00:00",
  "module": "phishing",
  "event_type": "email_analysis",
  "attack_type": "phish_email",
  "severity": "critica",
  "score": 1.0,
  "source": "email_analysis",
  "raw": { "summary": "…", "reasons": ["…"], "dangerous_urls": [{ "url": "…", "score": 1.0 }],
           "auth_failures": ["spf", "dmarc"], "auth_issues": ["…"], "url_stats": { "…": 0 } },
  "payload": { "request_id": "…", "verdict": "phish", "from": "…", "subject": "…", "message_id": "…" }
}
```

Severidad según el score global: `critica` ≥ 0.9 · `alta` ≥ 0.75 · `media` ≥ 0.5 · `baja` < 0.5.

Se publica (en paralelo, "mejor esfuerzo") en:

- **Elasticsearch**, índice `sicml-events` (`ELASTICSEARCH_URL`). Desactivable con `PHISHING_EVENTS_ES=0`.
- **PostgreSQL**, tabla `alerts` (`DATABASE_URL` o `PHISHING_DATABASE_URL`, necesita `psycopg`).
  Desactivable con `PHISHING_EVENTS_PG=0`. Sin `DATABASE_URL` se omite y se indica en `event.postgres.skipped`.

### Dashboard (`sic-ml-web`)

En **Phishing → Analizar correo (.eml)** se sube el archivo (arrastrar o elegir, máx. 10 MB). La ruta
`POST /api/phishing/email` lo reenvía al servicio, guarda el resultado en `scans`
(`scan_type = 'phishing-email'`) y en `audit_logs`, y muestra SPF/DKIM/DMARC, la tabla de URLs y el veredicto global.

- Si el servicio Python ya creó la alerta (tenía `DATABASE_URL`), se muestra «Alerta registrada».
- Si no, y el score es ≥ 0.75 con veredicto distinto de `clean`, la web crea la alerta automáticamente.
- En otro caso aparece el botón **Crear alerta** (`POST /api/phishing/email/alert {"scan_id": "..."}`, idempotente).

SQL: `sic-ml-web/postgres-local/008_phishing_email.sql` (vista `v_phishing_email` e índice de alertas).

### Logging, límites y pruebas

- Cada petición escribe una línea JSON en stdout (→ `logs/phishing.log` si rediriges uvicorn):
  `{"event": "email_analysis", "request_id": "…", "status": 200, "duration_ms": 41.2, "verdict": "phish", "score": 1.0, "urls": 5, "size_bytes": 1324, "es_indexed": true, "pg_alert_id": "…"}`
- Variables: `PHISHING_EML_MAX_BYTES` (10485760), `PHISHING_EMAIL_TIMEOUT` (20 s), `PHISHING_EVENTS_ES`, `PHISHING_EVENTS_PG`.
- Correos de ejemplo en `phishing/tests/samples/` (legítimo con SPF/DKIM/DMARC `pass`, phishing con
  dominio de la lista + enlace engañoso + IP, correo sin enlaces e inválido).
- Pruebas: `pip install -r requirements.txt` y `python -m pytest phishing/tests -q`
  (no publican nada: los tests desactivan Elasticsearch y PostgreSQL).
