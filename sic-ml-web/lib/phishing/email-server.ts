import { cookies } from "next/headers";
import { sql } from "drizzle-orm";
import { getDb } from "@/lib/db";
import { canWrite, isAppRole } from "@/lib/roles";
import { severityFor, type EmailAnalysisRecord } from "@/lib/phishing/email";

/** Usuario con sesión y rol de escritura, o el error HTTP a devolver. */
export async function requireWriter(): Promise<{ userId: string } | { error: string; status: number }> {
  const id = (await cookies()).get("sic_user")?.value;
  if (!id) return { error: "Inicia sesión para analizar correos.", status: 401 };
  let role: string | undefined;
  try {
    const profiles = await getDb().execute(
      sql`SELECT role FROM profiles WHERE id = ${id}::uuid AND deleted_at IS NULL LIMIT 1`,
    );
    role = (profiles[0] as { role?: string } | undefined)?.role;
  } catch {
    return { error: "No se pudo verificar tu rol con la base de datos.", status: 503 };
  }
  if (!isAppRole(role) || !canWrite(role)) return { error: "Tu rol no puede registrar análisis.", status: 403 };
  return { userId: id };
}

/** Inserta la alerta (tabla alerts) con el evento normalizado sicml.event.v1. */
export async function insertEmailAlert(a: EmailAnalysisRecord, userId: string): Promise<string | null> {
  const subject = (a.email.subject || "(sin asunto)").slice(0, 140);
  const label = a.verdict === "phish" ? "Correo de phishing" : "Correo sospechoso";
  const severity = severityFor(a.score);
  const event = {
    schema: "sicml.event.v1",
    "@timestamp": new Date().toISOString(),
    module: "phishing",
    event_type: "email_analysis",
    attack_type: "phish_email",
    severity,
    score: a.score,
    source: "email_analysis",
    raw: {
      summary: a.summary,
      reasons: a.reasons,
      dangerous_urls: a.urls
        .filter((u) => u.verdict === "phish" || u.verdict === "suspicious")
        .slice(0, 50)
        .map((u) => ({ url: u.url, score: u.score, verdict: u.verdict, blocklist_match: u.blocklist_match })),
      auth_failures: (["spf", "dkim", "dmarc"] as const).filter((m) => a.authentication[m] === "fail"),
      auth_issues: a.authentication.issues,
      url_stats: a.url_stats,
    },
    payload: {
      request_id: a.request_id,
      verdict: a.verdict,
      from: a.email.from,
      subject: a.email.subject,
      message_id: a.email.message_id,
      scan_id: a.id ?? null,
    },
  };
  const rows = await getDb().execute(sql`
    INSERT INTO alerts (title, module, attack_type, severity, score, payload, created_by)
    VALUES (${`${label}: ${subject}`}, 'phishing', 'phish_email', ${severity}::alert_severity, ${a.score},
            ${JSON.stringify(event)}::jsonb, ${userId}::uuid)
    RETURNING id
  `);
  return (rows[0] as { id?: string } | undefined)?.id ?? null;
}
