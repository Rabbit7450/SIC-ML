import { NextResponse } from "next/server";
import { sql } from "drizzle-orm";
import { getDb } from "@/lib/db";
import {
  AUTO_ALERT_SCORE,
  EML_MAX_BYTES,
  RISK_BY_EMAIL_VERDICT,
  compactAnalysis,
  type EmailAnalysisRecord,
} from "@/lib/phishing/email";
import { insertEmailAlert, requireWriter } from "@/lib/phishing/email-server";

export const dynamic = "force-dynamic";

/**
 * Análisis de un correo .eml: reenvía el archivo al servicio FastAPI
 * (`phishing/api.py`, POST /analyze-email), guarda el resultado en
 * PostgreSQL (`scans`, scan_type='phishing-email') + auditoría y, si el
 * servicio no creó la alerta y el score es alto, la crea aquí.
 */
export async function POST(request: Request) {
  const auth = await requireWriter();
  if ("error" in auth) return NextResponse.json({ error: auth.error }, { status: auth.status });

  let file: File | null = null;
  try {
    const form = await request.formData();
    const value = form.get("file");
    file = value instanceof File ? value : null;
  } catch {
    return NextResponse.json({ error: "Envía el correo como multipart/form-data (campo 'file')." }, { status: 400 });
  }
  if (!file || file.size === 0) {
    return NextResponse.json({ error: "Selecciona un archivo .eml no vacío." }, { status: 400 });
  }
  if (file.size > EML_MAX_BYTES) {
    return NextResponse.json(
      { error: `El correo supera el límite de ${EML_MAX_BYTES / (1024 * 1024)} MB.` },
      { status: 413 },
    );
  }

  const baseUrl = process.env.PHISHING_API_URL?.replace(/\/$/, "");
  if (!baseUrl) {
    return NextResponse.json(
      { error: "Servicio anti-phishing no configurado: define PHISHING_API_URL en el servidor." },
      { status: 503 },
    );
  }

  let analysis: EmailAnalysisRecord;
  try {
    const upstream = new FormData();
    upstream.append("file", file, file.name || "correo.eml");
    const headers: Record<string, string> = {};
    if (process.env.PHISHING_API_KEY) headers["x-api-key"] = process.env.PHISHING_API_KEY;
    const response = await fetch(`${baseUrl}/analyze-email`, {
      method: "POST",
      headers,
      body: upstream,
      cache: "no-store",
      signal: AbortSignal.timeout(30000),
    });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) {
      const detail =
        typeof (data as { detail?: unknown })?.detail === "string"
          ? (data as { detail: string }).detail
          : `El servicio anti-phishing respondió HTTP ${response.status}.`;
      // Errores del archivo (4xx) se devuelven tal cual; los del servicio como 502.
      const status = [400, 413, 415, 422].includes(response.status) ? response.status : 502;
      return NextResponse.json({ error: detail }, { status });
    }
    analysis = { ...(data as EmailAnalysisRecord), filename: file.name || null };
  } catch {
    return NextResponse.json(
      {
        error:
          "No se pudo contactar el servicio anti-phishing (o tardó demasiado). Levántalo con: uvicorn api:app --app-dir phishing --port 8089",
      },
      { status: 503 },
    );
  }

  const notes: string[] = [];
  analysis.alert_id = analysis.event?.postgres?.alert_id ?? null;

  // Persistencia: scans + auditoría + (si procede) alerta automática.
  try {
    const target = `email:${analysis.email.subject || analysis.email.message_id || file.name || analysis.request_id}`.slice(0, 500);
    const rows = await getDb().execute(sql`
      INSERT INTO scans (target_url, scan_type, status, risk_level, findings, created_by)
      VALUES (${target}, 'phishing-email', 'completed', ${RISK_BY_EMAIL_VERDICT[analysis.verdict]},
              ${JSON.stringify([compactAnalysis(analysis)])}::jsonb, ${auth.userId}::uuid)
      RETURNING id, created_at
    `);
    const scan = rows[0] as { id: string; created_at: Date | string } | undefined;
    if (scan) {
      analysis.id = scan.id;
      analysis.created_at = scan.created_at instanceof Date ? scan.created_at.toISOString() : String(scan.created_at);

      if (!analysis.alert_id && analysis.verdict !== "clean" && analysis.score >= AUTO_ALERT_SCORE) {
        analysis.alert_id = await insertEmailAlert(analysis, auth.userId);
        if (analysis.alert_id) notes.push("Alerta creada automáticamente (score alto).");
      }
      await getDb().execute(sql`
        UPDATE scans SET findings = ${JSON.stringify([compactAnalysis(analysis)])}::jsonb, updated_at = now()
        WHERE id = ${scan.id}::uuid
      `);
      await getDb().execute(sql`
        INSERT INTO audit_logs (actor_id, action, entity_table, entity_id, details)
        VALUES (${auth.userId}::uuid, 'phishing_email_scan', 'scans', ${scan.id}::uuid,
                jsonb_build_object('verdict', ${analysis.verdict}::text, 'score', ${analysis.score}::float8,
                                   'request_id', ${analysis.request_id}::text,
                                   'alert_id', ${analysis.alert_id ?? null}::text))
      `);
    }
  } catch (err) {
    console.error("[api/phishing/email] no se pudo guardar el análisis:", err);
    notes.push("El análisis no se pudo guardar en PostgreSQL.");
  }

  return NextResponse.json({ ...analysis, web_notes: notes });
}
