"use client";

import { ChangeEvent, DragEvent, FormEvent, useRef, useState } from "react";
import { BellPlus, CheckCircle2, FileUp, Loader2, Mail } from "lucide-react";
import { FadeIn } from "@/components/animations/fade-in";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { EmptyState } from "@/components/ui/empty-state";
import { Pagination } from "@/components/ui/pagination";
import { cn } from "@/lib/utils";
import { verdictClass as urlVerdictClass, verdictLabel as urlVerdictLabel } from "@/lib/phishing";
import {
  EML_MAX_BYTES,
  emailVerdictClass,
  emailVerdictLabel,
  type AuthResult,
  type EmailAnalysisRecord,
} from "@/lib/phishing/email";

const PAGE_SIZE = 5;

const authClass = (r: AuthResult) =>
  r === "pass"
    ? "border-secondary/30 bg-secondary/10 text-secondary"
    : r === "fail"
      ? "border-accent/30 bg-accent/10 text-accent"
      : "border-border bg-background-elevated text-muted";

const pct = (s: number | null | undefined) => (typeof s === "number" ? `${Math.round(s * 100)}%` : "—");

/** "Analizar correo (.eml)": subida, resultado detallado e historial. */
export function EmailAnalysisPanel({
  initialHistory,
  canWrite,
}: {
  initialHistory: EmailAnalysisRecord[];
  canWrite: boolean;
}) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [file, setFile] = useState<File | null>(null);
  const [dragging, setDragging] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [history, setHistory] = useState<EmailAnalysisRecord[]>(initialHistory);
  const [selected, setSelected] = useState<EmailAnalysisRecord | null>(null);
  const [page, setPage] = useState(1);

  function pick(f: File | null | undefined) {
    setError(null);
    if (!f) return;
    if (f.size > EML_MAX_BYTES) {
      setError(`El archivo supera el límite de ${EML_MAX_BYTES / (1024 * 1024)} MB.`);
      return;
    }
    if (!/\.(eml|txt)$/i.test(f.name) && f.type !== "message/rfc822") {
      setError("Selecciona un archivo .eml (exporta el correo como «Guardar como .eml»).");
      return;
    }
    setFile(f);
  }

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    if (!canWrite || loading || !file) return;
    setLoading(true);
    setError(null);
    try {
      const body = new FormData();
      body.append("file", file);
      const res = await fetch("/api/phishing/email", { method: "POST", body });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) {
        setError(data.error ?? "No se pudo analizar el correo");
        return;
      }
      const record = data as EmailAnalysisRecord;
      setSelected(record);
      setHistory((h) => [record, ...h].slice(0, 20));
      setPage(1);
      setFile(null);
      if (inputRef.current) inputRef.current.value = "";
    } catch {
      setError("Error de red al contactar la API");
    } finally {
      setLoading(false);
    }
  }

  function onAlertCreated(scanId: string, alertId: string) {
    const patch = (r: EmailAnalysisRecord) => (r.id === scanId ? { ...r, alert_id: alertId } : r);
    setHistory((h) => h.map(patch));
    setSelected((s) => (s ? patch(s) : s));
  }

  const visible = history.slice((page - 1) * PAGE_SIZE, page * PAGE_SIZE);

  return (
    <section className="space-y-6" aria-label="Análisis de correos">
      <FadeIn>
        <Card glow>
          <div className="mb-4">
            <h2 className="font-display text-lg">Analizar correo (.eml)</h2>
            <p className="mt-1 text-sm text-muted">
              Revisa SPF, DKIM y DMARC, extrae todas las URLs del cuerpo y las clasifica con el modelo. Si el correo
              es sospechoso o phishing se publica un evento y una alerta.
            </p>
          </div>
          {canWrite ? (
            <form onSubmit={onSubmit} className="space-y-3">
              <label
                htmlFor="eml-file"
                onDragOver={(e: DragEvent) => {
                  e.preventDefault();
                  setDragging(true);
                }}
                onDragLeave={() => setDragging(false)}
                onDrop={(e: DragEvent) => {
                  e.preventDefault();
                  setDragging(false);
                  pick(e.dataTransfer.files?.[0]);
                }}
                className={cn(
                  "flex cursor-pointer flex-col items-center justify-center gap-2 rounded-xl border border-dashed border-border px-4 py-8 text-center text-sm transition-colors hover:border-primary/50",
                  dragging && "border-primary bg-primary/5",
                )}
              >
                <FileUp className="h-6 w-6 text-muted" aria-hidden="true" />
                {file ? (
                  <span className="break-all font-mono">
                    {file.name} · {(file.size / 1024).toFixed(1)} KB
                  </span>
                ) : (
                  <span className="text-muted">Arrastra un .eml aquí o haz clic para elegirlo (máx. 10 MB)</span>
                )}
                <input
                  ref={inputRef}
                  id="eml-file"
                  type="file"
                  accept=".eml,message/rfc822"
                  className="sr-only"
                  disabled={loading}
                  onChange={(e: ChangeEvent<HTMLInputElement>) => pick(e.target.files?.[0])}
                />
              </label>
              <Button type="submit" disabled={loading || !file}>
                {loading ? (
                  <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
                ) : (
                  <Mail className="h-4 w-4" aria-hidden="true" />
                )}
                {loading ? "Analizando…" : "Analizar correo"}
              </Button>
              {error && (
                <p role="alert" className="text-sm text-accent">
                  {error}
                </p>
              )}
            </form>
          ) : (
            <p className="text-sm text-muted">
              El rol de solo lectura puede revisar el historial, pero no analizar nuevos correos.
            </p>
          )}
        </Card>
      </FadeIn>

      {selected && (
        <FadeIn>
          <EmailResult result={selected} canWrite={canWrite} onAlertCreated={onAlertCreated} />
        </FadeIn>
      )}

      <section className="space-y-3" aria-labelledby="email-history-title">
        <div className="flex items-baseline justify-between">
          <h2 id="email-history-title" className="font-display text-lg">Historial de correos</h2>
          <span className="text-xs text-muted">{history.length} registros</span>
        </div>
        {history.length ? (
          <div className="grid gap-2">
            {visible.map((item, i) => (
              <button
                key={item.id ?? `${item.request_id}-${i}`}
                type="button"
                onClick={() => setSelected(item)}
                className={cn(
                  "flex flex-wrap items-center justify-between gap-2 rounded-xl border border-border bg-card px-4 py-3 text-left text-sm transition-colors hover:border-primary/50",
                  selected?.request_id === item.request_id && "border-primary/60",
                )}
              >
                <span className="min-w-0 flex-1 truncate">
                  {item.email.subject || "(sin asunto)"}
                  <span className="ml-2 text-xs text-muted">{item.email.from}</span>
                </span>
                <span className="flex items-center gap-2 text-xs text-muted">
                  {item.created_at ? new Date(item.created_at).toLocaleString("es-BO") : "sesión actual"}
                  <Badge className={emailVerdictClass[item.verdict]}>
                    {emailVerdictLabel[item.verdict]} · {pct(item.score)}
                  </Badge>
                </span>
              </button>
            ))}
          </div>
        ) : (
          <EmptyState
            title="Sin correos analizados"
            description="Sube un archivo .eml para ver aquí su veredicto, autenticación y URLs."
          />
        )}
        {history.length ? <Pagination page={page} pageSize={PAGE_SIZE} total={history.length} onPage={setPage} /> : null}
      </section>
    </section>
  );
}

function EmailResult({
  result,
  canWrite,
  onAlertCreated,
}: {
  result: EmailAnalysisRecord;
  canWrite: boolean;
  onAlertCreated: (scanId: string, alertId: string) => void;
}) {
  const [creating, setCreating] = useState(false);
  const [alertError, setAlertError] = useState<string | null>(null);
  const auth = result.authentication;
  const issues = auth.issues.filter((i) => i.includes("distinto"));
  const es = result.event?.elasticsearch;

  async function createAlert() {
    if (!result.id || creating) return;
    setCreating(true);
    setAlertError(null);
    try {
      const res = await fetch("/api/phishing/email/alert", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ scan_id: result.id }),
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok || !data.alert_id) {
        setAlertError(data.error ?? "No se pudo crear la alerta");
        return;
      }
      onAlertCreated(result.id, data.alert_id);
    } catch {
      setAlertError("Error de red al crear la alerta");
    } finally {
      setCreating(false);
    }
  }

  return (
    <Card className="space-y-5">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div className="min-w-0 space-y-1">
          <p className="text-xs uppercase tracking-wide text-muted">Veredicto global</p>
          <p className="break-words font-display text-lg">{result.email.subject || "(sin asunto)"}</p>
          <p className="break-all text-xs text-muted">
            De: {result.email.from ?? "—"}
            {result.email.reply_to ? ` · Responder a: ${result.email.reply_to}` : ""}
          </p>
        </div>
        <div
          className={cn(
            "flex flex-col items-center rounded-xl border px-5 py-3 text-center",
            emailVerdictClass[result.verdict],
          )}
        >
          <span className="font-display text-2xl leading-none">{emailVerdictLabel[result.verdict]}</span>
          <span className="mt-1 text-xs">score {pct(result.score)}</span>
        </div>
      </div>

      <p className="text-sm">{result.summary}</p>

      <div>
        <h3 className="mb-2 text-sm font-medium">Autenticación del remitente</h3>
        <div className="flex flex-wrap gap-2">
          {(["spf", "dkim", "dmarc"] as const).map((m) => (
            <Badge key={m} className={cn("normal-case", authClass(auth[m]))}>
              {m.toUpperCase()}: {auth[m]}
            </Badge>
          ))}
          {issues.map((i) => (
            <Badge key={i} className="border-warning/30 bg-warning/10 normal-case text-warning">
              {i}
            </Badge>
          ))}
        </div>
      </div>

      <div>
        <h3 className="mb-2 text-sm font-medium">
          URLs encontradas ({result.url_stats.total}
          {result.url_stats.truncated ? ", lista recortada" : ""})
        </h3>
        {result.urls.length ? (
          <div className="overflow-x-auto rounded-xl border border-border">
            <table className="w-full text-left text-sm">
              <thead className="bg-background-elevated text-xs text-muted">
                <tr>
                  <th className="px-3 py-2 font-medium">URL</th>
                  <th className="px-3 py-2 font-medium">Origen</th>
                  <th className="px-3 py-2 font-medium">Score</th>
                  <th className="px-3 py-2 font-medium">Veredicto</th>
                </tr>
              </thead>
              <tbody>
                {result.urls.map((u) => (
                  <tr key={u.url} className="border-t border-border align-top">
                    <td className="max-w-[28rem] px-3 py-2">
                      <p className="break-all font-mono text-xs">{u.url}</p>
                      {(u.text_mismatch || u.obfuscated || u.blocklist_match) && (
                        <p className="mt-1 text-xs text-warning">
                          {[
                            u.blocklist_match && `En lista de phishing (${u.blocklist_match})`,
                            u.text_mismatch && `El texto visible muestra otro dominio: «${u.texts[0] ?? ""}»`,
                            u.obfuscated && "URL ofuscada",
                          ]
                            .filter(Boolean)
                            .join(" · ")}
                        </p>
                      )}
                    </td>
                    <td className="px-3 py-2 text-xs text-muted">{u.origins.join(", ")}</td>
                    <td className="px-3 py-2 tabular-nums">{pct(u.score)}</td>
                    <td className="px-3 py-2">
                      <Badge className={urlVerdictClass[u.verdict]}>{urlVerdictLabel[u.verdict]}</Badge>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <p className="text-sm text-muted">El correo no contiene URLs.</p>
        )}
      </div>

      <div className="flex flex-wrap items-center gap-3 border-t border-border pt-4 text-sm">
        {result.alert_id ? (
          <span className="inline-flex items-center gap-1.5 text-secondary">
            <CheckCircle2 className="h-4 w-4" aria-hidden="true" /> Alerta registrada
          </span>
        ) : canWrite && result.id ? (
          <Button
            type="button"
            variant={result.verdict === "clean" ? "outline" : "danger"}
            size="sm"
            onClick={createAlert}
            disabled={creating}
          >
            {creating ? (
              <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
            ) : (
              <BellPlus className="h-4 w-4" aria-hidden="true" />
            )}
            Crear alerta
          </Button>
        ) : null}
        {es && (
          <span className="text-xs text-muted">
            Elasticsearch: {es.indexed ? "evento indexado" : `no indexado${es.error || es.skipped ? ` (${es.skipped ?? "servicio no disponible"})` : ""}`}
          </span>
        )}
        <span className="text-xs text-muted">
          {result.created_at ? new Date(result.created_at).toLocaleString("es-BO") : "sesión actual"} · id {result.request_id.slice(0, 8)}
        </span>
        {alertError && (
          <p role="alert" className="w-full text-sm text-accent">
            {alertError}
          </p>
        )}
      </div>
    </Card>
  );
}
