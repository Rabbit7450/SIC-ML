"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import { CircleDot, Filter, Globe2, MapPin, Pause, Play, Radio, ShieldAlert } from "lucide-react";
import Map from "ol/Map";
import View from "ol/View";
import TileLayer from "ol/layer/Tile";
import OSM from "ol/source/OSM";
import VectorLayer from "ol/layer/Vector";
import VectorSource from "ol/source/Vector";
import Feature from "ol/Feature";
import Point from "ol/geom/Point";
import Overlay from "ol/Overlay";
import { fromLonLat } from "ol/proj";
import { Circle as CircleStyle, Fill, Stroke, Style, Text } from "ol/style";
import "ol/ol.css";

type MapEvent = {
  id: string;
  date: string;
  label: string;
  region: string;
  detail: string;
  source: string;
  scope: "city" | "national" | "international";
  kind: "phishing" | "malware" | "ransomware" | "data_exposure";
  marker: string;
  tone: "accent" | "warning" | "primary" | "secondary";
  href: string;
  lon: number;
  lat: number;
};

// Los pines de ciudad usan la sede o ciudad identificada por la fuente. Para
// campañas nacionales, la coordenada es una referencia cartográfica de Bolivia,
// no la ubicación atribuida a los atacantes ni un incidente puntual.
const EVENTS: MapEvent[] = [
  {
    id: "bo-pando-mobile",
    date: "08 DIC 2026", label: "Fraude en banca móvil", region: "Cobija, Pando · Bolivia", scope: "city", tone: "accent",
    kind: "phishing", marker: "BO",
    detail: "La Fiscalía de Pando reportó 27 denuncias; el mayor monto informado fue Bs 95.000. Se alertó sobre aplicaciones de origen dudoso y el riesgo para cuentas móviles.",
    source: "Bolivia TV / Fiscalía Departamental de Pando", href: "https://www.boliviatv.bo/principal/nota.php?noticia=afc82599b017b03b104a29c70692bc3d", lon: -68.7692, lat: -11.0267,
  },
  {
    id: "bo-ransomware-radar",
    date: "09–15 DIC 2026", label: "Actividad ransomware", region: "Bolivia · indicador nacional", scope: "national", tone: "accent",
    kind: "ransomware", marker: "BO",
    detail: "El radar de CSIRT 360 registró 211 detecciones en esa ventana, con un pico diario de 116. Es telemetría de monitoreo; no equivale a 211 víctimas confirmadas.",
    source: "CSIRT 360 · Radar de ransomware", href: "https://csirt360.com/ransomware?days=7", lon: -64.7, lat: -16.55,
  },
  {
    id: "bo-government-exposure",
    date: "15–17 NOV 2026", label: "Accesos y filtraciones denunciados", region: "La Paz · Bolivia", scope: "city", tone: "warning",
    kind: "data_exposure", marker: "BO",
    detail: "Hacking Bolivia alertó sobre bases atribuidas a Senarecom, Cancillería, Ejército y Cámara de Senadores. Cancillería admitió un incidente y Senarecom reportó accesos no autorizados; otras atribuciones no tenían confirmación pública.",
    source: "Bolivia Verifica / comunicados institucionales", href: "https://boliviaverifica.bo/ataques-informaticos-como-operan-los-ciberdelincuentes-y-que-riesgos-representan/", lon: -68.1193, lat: -16.4897,
  },
  {
    id: "bo-leaks-attributed",
    date: "02 AGO–14 NOV 2026", label: "Filtraciones atribuidas a instituciones", region: "Bolivia · alcance nacional", scope: "national", tone: "warning",
    kind: "data_exposure", marker: "BO",
    detail: "Un actor publicó 27 bases atribuidas a 20 instituciones. La investigación advierte que las cifras declaradas por los atacantes no habían sido auditadas; se presenta como atribución, no como hecho confirmado en cada entidad.",
    source: "El País · investigación 'Las filtraciones bolivianas, una por una'", href: "https://elpais.bo/nacional/20261119_las-filtraciones-bolivianas-una-por-una.html", lon: -63.9, lat: -17.4,
  },
  {
    id: "us-aitm-code-conduct", date: "14–16 ABR 2026", label: "AiTM con señuelo de conducta", region: "Estados Unidos y 25 países", scope: "international", kind: "phishing", marker: "US", tone: "accent",
    detail: "Microsoft observó campañas contra más de 35.000 usuarios de más de 13.000 organizaciones. Los señuelos llevaron a flujos adversary-in-the-middle para robar tokens de sesión.",
    source: "Microsoft Security", href: "https://www.microsoft.com/en-us/security/blog/2026/05/04/breaking-the-code-multi-stage-code-of-conduct-phishing-campaign-leads-to-aitm-token-compromise/", lon: -98.4, lat: 39.5,
  },
  {
    id: "us-bec-payroll", date: "01 JUN 2026", label: "BEC: nómina y pagos", region: "Estados Unidos", scope: "national", kind: "phishing", marker: "US", tone: "accent",
    detail: "Campaña automatizada de compromiso de correo empresarial dirigida a más de 67.000 usuarios; suplantó ejecutivos para desviar pagos y obtener información financiera.",
    source: "Microsoft Security", href: "https://www.microsoft.com/en-us/security/blog/2026/07/23/email-threat-landscape-q2-2026-trends-and-insights/", lon: -96.6, lat: 35.5,
  },
  {
    id: "us-qr-legal", date: "19 AGO 2026", label: "QR phishing en sector legal", region: "Estados Unidos", scope: "national", kind: "phishing", marker: "US", tone: "accent",
    detail: "Documentos personalizados con QR dirigieron a flujos de código de dispositivo. Microsoft registró más de 10.000 usuarios objetivo en más de 4.800 organizaciones.",
    source: "Microsoft Security", href: "https://www.microsoft.com/en-us/security/blog/2026/11/05/email-threat-landscape-q3-2026-trends-and-insights/", lon: -77.6, lat: 38.9,
  },
  {
    id: "global-m365-outage", date: "NOV 2026", label: "Suplantación de caída Microsoft 365", region: "Campaña multisegmento · alcance no geolocalizado", scope: "international", kind: "phishing", marker: "GLB", tone: "accent",
    detail: "Microsoft documentó correos que imitaban comunicaciones de disponibilidad de Microsoft 365 y usaban enlaces de restauración hacia destinos ajenos a Microsoft.",
    source: "Microsoft Security", href: "https://www.microsoft.com/en-us/security/blog/2026/11/16/high-volume-phishing-campaign-uses-microsoft-365-outage-lures-target-multiple-industry-sectors-2/", lon: -15, lat: 20,
  },
  {
    id: "ua-zimbra", date: "23 JUL 2026", label: "Phishing zero-click contra Zimbra", region: "Ucrania y organizaciones occidentales", scope: "international", kind: "phishing", marker: "UA", tone: "accent",
    detail: "Socios de NCSC alertaron sobre una campaña atribuida a actores rusos contra usuarios Zimbra; la actividad se probó primero contra víctimas ucranianas y después contra miembros de la OTAN.",
    source: "NCSC Reino Unido", href: "https://www.ncsc.gov.uk/news/uk-and-partners-expose-russian-state-supported-actors-for-new-zero-click-phishing-campaign", lon: 30.52, lat: 50.45,
  },
  {
    id: "ca-helpdesk-vishing", date: "28 OCT 2026", label: "Vishing de mesa de ayuda", region: "Canadá", scope: "national", kind: "phishing", marker: "CA", tone: "accent",
    detail: "El Centro Canadiense de Ciberseguridad alertó de llamadas que suplantaban soporte TI y conducían a inicios de sesión fraudulentos, con foco reciente en sectores legal y financiero.",
    source: "Canadian Centre for Cyber Security", href: "https://www.cyber.gc.ca/en/alerts-advisories/al26-028-ongoing-help-desk-voice-phishing-campaign-targeting-canadian-organizations", lon: -75.7, lat: 45.42,
  },
  {
    id: "sg-apple-crypto", date: "07 AGO 2026", label: "Suplantación Apple y criptoactivos", region: "Singapur", scope: "city", kind: "phishing", marker: "SG", tone: "accent",
    detail: "La Policía de Singapur informó al menos cinco casos y pérdidas de al menos US$195.000; los atacantes dirigían a víctimas a sitios falsos para capturar credenciales y OTP.",
    source: "Singapore Police Force", href: "https://www.police.gov.sg/media-hub/news/2026/08/20260821_police_advisory_on_apple_impersonation_cryptocurrency_account_compromise_scams", lon: 103.82, lat: 1.35,
  },
  {
    id: "eu-passkey-sso", date: "SEP 2026", label: "Phishing de passkeys y SSO", region: "Europa · campaña global", scope: "international", kind: "phishing", marker: "EU", tone: "accent",
    detail: "CERT-EU resumió una campaña activa desde mayo contra empleados corporativos, con ingeniería social de passkeys/SSO y sitios AiTM o flujos de código de dispositivo.",
    source: "CERT-EU", href: "https://cert.europa.eu/publications/threat-intelligence/cb26-10/", lon: 4.35, lat: 50.85,
  },
  {
    id: "sg-whatsapp-malware", date: "28 OCT 2026", label: "Malware por archivos de WhatsApp", region: "Singapur", scope: "city", kind: "malware", marker: "SG", tone: "warning",
    detail: "SingCERT recibió reportes de archivos maliciosos enviados desde cuentas comprometidas de WhatsApp; al abrirlos, algunas víctimas vieron propagación no autorizada a sus contactos.",
    source: "Cyber Security Agency of Singapore", href: "https://www.csa.gov.sg/alerts-and-advisories/advisories/ad-2026-013/", lon: 103.95, lat: 1.22,
  },
  {
    id: "au-clickfix", date: "MAY 2026", label: "ClickFix distribuye Vidar Stealer", region: "Australia", scope: "national", kind: "malware", marker: "AU", tone: "warning",
    detail: "ACSC reportó ataques a infraestructura australiana mediante sitios WordPress comprometidos que redirigían a la cadena ClickFix y a distribución de malware Vidar.",
    source: "Australian Cyber Security Centre", href: "https://www.cyber.gov.au/sites/default/files/2026-05/ClickFix%20distributing%20Vidar%20Stealer%20via%20WordPress%20targeting%20Australian%20infrastructure.pdf", lon: 133.78, lat: -25.27,
  },
];

const TONE_FILL: Record<MapEvent["tone"], string> = {
  accent: "#b54747",
  warning: "#956317",
  primary: "#315b86",
  secondary: "#377c69",
};

function pointStyle(ev: MapEvent) {
  return new Style({
    image: new CircleStyle({
      radius: ev.kind === "phishing" ? 8 : 7,
      fill: new Fill({ color: TONE_FILL[ev.tone] }),
      stroke: new Stroke({ color: "#ffffff", width: 2 }),
    }),
    text: new Text({
      text: ev.marker,
      offsetY: -14,
      fill: new Fill({ color: "#e7edf3" }),
      stroke: new Stroke({ color: "rgba(9,18,27,.85)", width: 3 }),
      font: "600 11px 'DM Sans', system-ui, sans-serif",
    }),
  });
}

export function AttackMapOL() {
  const mapRef = useRef<HTMLDivElement>(null);
  const popupRef = useRef<HTMLDivElement>(null);
  const [running, setRunning] = useState(true);
  const [activeId, setActiveId] = useState(EVENTS[0].id);
  const [filter, setFilter] = useState<"all" | "phishing" | "other">("all");
  const mapObj = useRef<Map | null>(null);
  const visibleEvents = useMemo(
    () => EVENTS.filter((event) => filter === "all" || (filter === "phishing" ? event.kind === "phishing" : event.kind !== "phishing")),
    [filter],
  );
  const phishingCount = EVENTS.filter((event) => event.kind === "phishing").length;

  useEffect(() => {
    if (!visibleEvents.some((event) => event.id === activeId)) setActiveId(visibleEvents[0].id);
  }, [activeId, visibleEvents]);

  // Construcción del mapa (una vez).
  useEffect(() => {
    if (!mapRef.current || mapObj.current) return;

    const source = new VectorSource<Feature<Point>>();
    visibleEvents.forEach((ev) => {
      const f = new Feature({ geometry: new Point(fromLonLat([ev.lon, ev.lat])), ev });
      f.setStyle(pointStyle(ev));
      source.addFeature(f);
    });

    const overlay = new Overlay({
      element: popupRef.current ?? undefined,
      positioning: "bottom-center",
      offset: [0, -12],
      stopEvent: false,
    });

    const map = new Map({
      target: mapRef.current,
      layers: [new TileLayer({ source: new OSM(), preload: 4 }), new VectorLayer({ source })],
      view: new View({ center: fromLonLat([-15, 20]), zoom: 2.2, minZoom: 1.5 }),
      controls: [],
      overlays: [overlay],
    });

    map.on("click", (evt) => {
      const hit = map.forEachFeatureAtPixel(evt.pixel, (f) => f as Feature<Point>);
      const el = popupRef.current;
      if (hit) {
        const ev = hit.get("ev") as MapEvent;
        setActiveId(ev.id);
        if (el) el.style.display = "block";
        overlay.setPosition(evt.coordinate);
        map.getView().animate({ center: evt.coordinate, zoom: Math.max(map.getView().getZoom() ?? 2.2, 3.4), duration: 500 });
      } else if (el) {
        el.style.display = "none";
        overlay.setPosition(undefined);
      }
    });

    mapObj.current = map;
    return () => {
      map.setTarget(undefined);
      mapObj.current = null;
    };
  }, [visibleEvents]);


  // Rotación automática del evento activo.
  useEffect(() => {
    if (!running) return;
    const id = setInterval(() => {
      const index = visibleEvents.findIndex((event) => event.id === activeId);
      setActiveId(visibleEvents[(index + 1) % visibleEvents.length].id);
    }, 4200);
    return () => clearInterval(id);
  }, [activeId, running, visibleEvents]);

  // Centrar en el evento activo.
  useEffect(() => {
    const map = mapObj.current;
    if (!map) return;
    const ev = visibleEvents.find((event) => event.id === activeId) ?? visibleEvents[0];
    map.getView().animate({ center: fromLonLat([ev.lon, ev.lat]), zoom: 3.2, duration: 600 });
  }, [activeId, visibleEvents]);

  const current = visibleEvents.find((event) => event.id === activeId) ?? visibleEvents[0];

  return (
    <section aria-labelledby="map-title" className="overflow-hidden rounded-2xl border border-border bg-card shadow-sm">
      <header className="flex items-start justify-between gap-4 border-b border-border px-5 py-4">
        <div>
          <p className="flex items-center gap-2 text-xs font-semibold uppercase tracking-[.16em] text-primary">
            <Radio aria-hidden="true" className="h-4 w-4" /> Threat intelligence
          </p>
          <h2 id="map-title" className="mt-1 text-xl font-semibold">Mapa de actividad cibernética</h2>
          <p className="mt-1 text-xs text-muted">{EVENTS.length} referencias documentadas · {phishingCount} de phishing ({Math.round((phishingCount / EVENTS.length) * 100)}%)</p>
        </div>
        <button
          aria-label={running ? "Pausar rotación del mapa" : "Reanudar rotación del mapa"}
          aria-pressed={running}
          onClick={() => setRunning(!running)}
          className="flex min-h-11 min-w-11 items-center justify-center rounded-lg border border-border text-muted transition hover:bg-background-elevated focus-visible:outline-2 focus-visible:outline-primary"
        >
          {running ? <Pause className="h-4 w-4" /> : <Play className="h-4 w-4" />}
        </button>
      </header>
      <div className="flex flex-wrap items-center gap-2 border-b border-border bg-background-elevated/45 px-5 py-3" aria-label="Filtrar referencias del mapa">
        <Filter className="h-3.5 w-3.5 text-muted" aria-hidden="true" />
        {([
          ["all", "Todas", EVENTS.length],
          ["phishing", "Phishing", phishingCount],
          ["other", "Otros vectores", EVENTS.length - phishingCount],
        ] as const).map(([value, label, count]) => (
          <button key={value} type="button" aria-pressed={filter === value} onClick={() => setFilter(value)} className="min-h-9 rounded-full border border-border px-3 text-xs font-medium transition hover:bg-card focus-visible:outline-2 focus-visible:outline-primary aria-[pressed=true]:border-accent/40 aria-[pressed=true]:bg-accent/10 aria-[pressed=true]:text-accent">
            {label} <span className="ml-1 font-mono">{count}</span>
          </button>
        ))}
      </div>
      <div className="grid lg:grid-cols-[1.55fr_.85fr]">
        <div className="relative">
          <div
            ref={mapRef}
            className="h-[380px] w-full lg:h-[500px]"
            role="application"
            aria-label="Mapa de Bolivia con referencias documentadas de actividad cibernética"
          />
          <div
            ref={popupRef}
            className="pointer-events-none absolute z-10 hidden max-w-[240px] rounded-xl border border-border bg-card/95 px-3 py-2 text-xs shadow-lg backdrop-blur"
          >
            <p className="font-mono text-[10px] uppercase tracking-wider text-muted">{current.date}</p>
            <p className="mt-0.5 font-semibold text-foreground">{current.label}</p>
            <p className="text-muted">{current.region}</p>
          </div>
          <div className="absolute bottom-3 left-3 z-10 flex flex-wrap gap-x-4 gap-y-1 rounded-lg bg-card/80 px-3 py-1.5 text-[10px] text-muted backdrop-blur">
            <span className="flex items-center gap-1.5"><CircleDot className="h-3 w-3 text-primary" aria-hidden="true" /> Ciudad, país o alcance internacional</span>
            <span className="flex items-center gap-1.5"><span className="h-2 w-2 rounded-full bg-accent" /> Phishing</span>
            <span className="flex items-center gap-1.5"><span className="h-2 w-2 rounded-full bg-warning" /> Otro vector</span>
          </div>
        </div>
        <aside className="border-t border-border p-5 lg:border-l lg:border-t-0">
          <p className="text-xs font-semibold uppercase tracking-[.14em] text-muted">Referencia seleccionada</p>
          <div className="mt-3 rounded-xl border border-primary/20 bg-primary/5 p-4">
            <div className="flex items-center gap-2 text-primary">
              <ShieldAlert className="h-4 w-4" aria-hidden="true" />
              <span className="font-mono text-xs">{current.date}</span>
            </div>
            <p className="mt-3 font-medium leading-snug">{current.label}</p>
            <p className="mt-2 inline-flex rounded-full border border-border bg-card px-2 py-0.5 font-mono text-[10px] uppercase text-muted">{current.kind.replace("_", " ")}</p>
            <p className="mt-1 flex items-start gap-1.5 text-sm text-muted"><MapPin className="mt-0.5 h-3.5 w-3.5 shrink-0" aria-hidden="true" /> Alcance: {current.region}</p>
            <p className="mt-3 text-sm leading-5 text-muted">{current.detail}</p>
            <a href={current.href} target="_blank" rel="noreferrer" className="mt-4 inline-flex text-sm font-medium text-primary hover:underline">
              Ver fuente: {current.source}
            </a>
          </div>
          <div className="mt-3 grid gap-2" aria-label="Referencias del mapa">
            {visibleEvents.map((ev) => (
              <button
                key={ev.id}
                type="button"
                aria-pressed={activeId === ev.id}
                onClick={() => setActiveId(ev.id)}
                className="rounded-lg border border-border px-3 py-2 text-left text-xs transition hover:bg-background-elevated focus-visible:outline-2 focus-visible:outline-primary aria-[pressed=true]:border-primary/40 aria-[pressed=true]:bg-primary/5"
              >
                <span className="font-mono text-[10px] text-muted">{ev.date}</span>
                <span className="ml-2 font-medium text-foreground">{ev.label}</span>
              </button>
            ))}
          </div>
          <p className="mt-4 text-xs leading-5 text-muted">
            <Globe2 className="mr-1 inline h-3.5 w-3.5" aria-hidden="true" /> Fuentes públicas fechadas. Los pines nacionales e internacionales son referencias cartográficas, no geolocalizaciones de atacantes ni confirmaciones de todas las atribuciones.
          </p>
        </aside>
      </div>
    </section>
  );
}
