import { NextResponse } from "next/server";
import { sql } from "drizzle-orm";
import { z } from "zod";
import { getDb } from "@/lib/db";
import { compactAnalysis, type EmailAnalysisRecord } from "@/lib/phishing/email";
import { insertEmailAlert, requireWriter } from "@/lib/phishing/email-server";

export const dynamic = "force-dynamic";

const schema = z.object({ scan_id: z.string().uuid() });

/**
 * "Crear alerta" manual desde el análisis de un correo guardado en `scans`.
 * Idempotente: si el análisis ya tiene alerta, devuelve la existente.
 */
export async function POST(request: Request) {
  const auth = await requireWriter();
  if ("error" in auth) return NextResponse.json({ error: auth.error }, { status: auth.status });

  const parsed = schema.safeParse(await request.json().catch(() => null));
  if (!parsed.success) return NextResponse.json({ error: "scan_id inválido." }, { status: 400 });

  try {
    const rows = await getDb().execute(sql`
      SELECT id, findings FROM scans
      WHERE id = ${parsed.data.scan_id}::uuid AND scan_type = 'phishing-email' AND deleted_at IS NULL
      LIMIT 1
    `);
    const scan = rows[0] as { id: string; findings: unknown } | undefined;
    const analysis = (Array.isArray(scan?.findings) ? scan.findings[0] : undefined) as EmailAnalysisRecord | undefined;
    if (!scan || !analysis) return NextResponse.json({ error: "Análisis no encontrado." }, { status: 404 });
    if (analysis.alert_id) return NextResponse.json({ alert_id: analysis.alert_id, created: false });

    analysis.id = scan.id;
    analysis.alert_id = await insertEmailAlert(analysis, auth.userId);
    await getDb().execute(sql`
      UPDATE scans SET findings = ${JSON.stringify([compactAnalysis(analysis)])}::jsonb, updated_at = now()
      WHERE id = ${scan.id}::uuid
    `);
    await getDb().execute(sql`
      INSERT INTO audit_logs (actor_id, action, entity_table, entity_id, details)
      VALUES (${auth.userId}::uuid, 'phishing_email_alert', 'alerts', ${analysis.alert_id}::uuid,
              jsonb_build_object('scan_id', ${scan.id}::text))
    `);
    return NextResponse.json({ alert_id: analysis.alert_id, created: true }, { status: 201 });
  } catch (err) {
    console.error("[api/phishing/email/alert] error:", err);
    return NextResponse.json({ error: "No se pudo crear la alerta en PostgreSQL." }, { status: 503 });
  }
}
