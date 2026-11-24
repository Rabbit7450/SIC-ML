-- 008 · Análisis de correos .eml (POST /api/phishing/email → servicio FastAPI /analyze-email).
-- Cada análisis se guarda en scans con scan_type = 'phishing-email' (findings[0] = resultado completo).
-- Las alertas phish_email van a alerts (module = 'phishing', attack_type = 'phish_email').

COMMENT ON COLUMN scans.scan_type IS
  'phishing-heuristic (histórico) | phishing-ml (URL: blocklist + modelo) | phishing-email (correo .eml)';

CREATE INDEX IF NOT EXISTS alerts_attack_type_idx ON alerts (attack_type, created_at DESC) WHERE deleted_at IS NULL;

-- Vista de solo lectura para DBeaver: historial de correos analizados.
CREATE OR REPLACE VIEW v_phishing_email AS
SELECT s.id,
       s.created_at,
       s.risk_level,
       s.findings -> 0 ->> 'verdict'                     AS verdict,
       (s.findings -> 0 ->> 'score')::double precision   AS score,
       s.findings -> 0 -> 'email' ->> 'from'             AS sender,
       s.findings -> 0 -> 'email' ->> 'subject'          AS subject,
       s.findings -> 0 -> 'authentication' ->> 'spf'     AS spf,
       s.findings -> 0 -> 'authentication' ->> 'dkim'    AS dkim,
       s.findings -> 0 -> 'authentication' ->> 'dmarc'   AS dmarc,
       (s.findings -> 0 -> 'url_stats' ->> 'total')::int AS urls,
       s.findings -> 0 ->> 'alert_id'                    AS alert_id,
       s.created_by
FROM scans s
WHERE s.deleted_at IS NULL AND s.scan_type = 'phishing-email'
ORDER BY s.created_at DESC;
