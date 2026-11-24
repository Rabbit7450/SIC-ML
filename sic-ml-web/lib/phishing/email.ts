/**
 * Tipos y utilidades del análisis de correos .eml.
 *
 * Reflejan la respuesta del servicio FastAPI (`phishing/api.py`, endpoint
 * POST /analyze-email) y lo que se guarda en PostgreSQL (`scans`,
 * scan_type = 'phishing-email').
 */
import type { PhishingSource } from "@/lib/phishing";

export const EML_MAX_BYTES = 10 * 1024 * 1024;

export type EmailVerdict = "clean" | "suspicious" | "phish";
export type UrlVerdict = "phish" | "suspicious" | "legit" | "unknown";
export type AuthResult = "pass" | "fail" | "absent" | string;

export type EmailUrlResult = {
  url: string;
  verdict: UrlVerdict;
  score: number | null;
  classifier_score?: number | null;
  model_score: number | null;
  rule_score: number | null;
  source: PhishingSource;
  blocklist_match: string | null;
  origins: ("plain" | "html")[];
  attributes: string[];
  texts: string[];
  obfuscated: boolean;
  text_mismatch: boolean;
  occurrences: number;
  features?: Record<string, number>;
  notes?: string[];
};

export type EmailAuthentication = {
  from: string | null;
  return_path: string | null;
  reply_to: string | null;
  subject: string | null;
  spf: AuthResult;
  dkim: AuthResult;
  dmarc: AuthResult;
  has_dkim_signature: boolean;
  received_spf: string | null;
  from_domain: string | null;
  return_path_domain: string | null;
  reply_to_domain: string | null;
  issues: string[];
};

export type EmailAnalysis = {
  request_id: string;
  analyzed_at: string;
  duration_ms: number;
  email: {
    from: string | null;
    reply_to: string | null;
    subject: string | null;
    message_id: string | null;
    date: string | null;
    size_bytes: number;
  };
  authentication: EmailAuthentication;
  urls: EmailUrlResult[];
  url_stats: { total: number; phish: number; suspicious: number; legit: number; truncated: boolean };
  url_max_score: number;
  auth_risk: number;
  score: number;
  verdict: EmailVerdict;
  summary: string;
  reasons: string[];
  event?: {
    published: boolean;
    event: Record<string, unknown> | null;
    elasticsearch?: { indexed: boolean; error?: string; skipped?: string };
    postgres?: { alert_id: string | null; error?: string; skipped?: string };
  };
};

/** Análisis guardado (scans) + alerta asociada, si existe. */
export type EmailAnalysisRecord = EmailAnalysis & {
  id?: string | null;
  created_at?: string | null;
  alert_id?: string | null;
  filename?: string | null;
};

export const emailVerdictLabel: Record<EmailVerdict, string> = {
  phish: "Phishing",
  suspicious: "Sospechoso",
  clean: "Limpio",
};

export const emailVerdictClass: Record<EmailVerdict, string> = {
  phish: "border-accent/30 bg-accent/10 text-accent",
  suspicious: "border-warning/30 bg-warning/10 text-warning",
  clean: "border-secondary/30 bg-secondary/10 text-secondary",
};

export const RISK_BY_EMAIL_VERDICT: Record<EmailVerdict, string> = {
  phish: "alto",
  suspicious: "medio",
  clean: "bajo",
};

export function severityFor(score: number): "critica" | "alta" | "media" | "baja" {
  if (score >= 0.9) return "critica";
  if (score >= 0.75) return "alta";
  if (score >= 0.5) return "media";
  return "baja";
}

/** Score a partir del cual la web crea la alerta sola si el servicio Python no lo hizo. */
export const AUTO_ALERT_SCORE = 0.75;

/** Copia ligera para guardar en jsonb (sin features ni notas por URL). */
export function compactAnalysis(a: EmailAnalysisRecord): EmailAnalysisRecord {
  return {
    ...a,
    urls: a.urls.map((u) => {
      const { features: _f, notes: _n, ...rest } = u;
      void _f;
      void _n;
      return rest;
    }),
    event: a.event ? { ...a.event, event: null } : undefined,
  };
}
