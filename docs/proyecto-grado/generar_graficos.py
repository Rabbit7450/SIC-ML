#!/usr/bin/env python3
"""Genera los gráficos originales del documento de proyecto de grado SIC-ML."""
from __future__ import annotations

import json
import subprocess
import textwrap
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle
from PIL import Image

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]
OUT = BASE / "figuras"
OUT.mkdir(parents=True, exist_ok=True)

COLORS = {
    "navy": "#17324D", "blue": "#2E6F9E", "cyan": "#DCEEF5",
    "green": "#2A6F62", "mint": "#DDF0E9", "amber": "#D99B2B",
    "cream": "#FFF3D6", "red": "#B54A4A", "rose": "#F9E3E3",
    "gray": "#5C6670", "light": "#F3F5F7", "purple": "#66558E",
}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "figure.dpi": 150})


def save(fig, name: str) -> None:
    fig.savefig(OUT / f"{name}.png", bbox_inches="tight", facecolor="white", dpi=180)
    plt.close(fig)


def dot(name: str, body: str, engine: str = "dot") -> None:
    source = f'''digraph G {{
      graph [bgcolor="white", pad="0.18", nodesep="0.42", ranksep="0.55",
             fontname="DejaVu Sans", fontsize=12, labelloc="t", splines=ortho];
      node [fontname="DejaVu Sans", fontsize=10, style="rounded,filled",
            fillcolor="{COLORS['light']}", color="{COLORS['navy']}", penwidth=1.2,
            margin="0.12,0.08"];
      edge [fontname="DejaVu Sans", fontsize=9, color="{COLORS['gray']}", arrowsize=0.75];
      {body}
    }}'''
    src = OUT / f"{name}.dot"
    src.write_text(source, encoding="utf-8")
    subprocess.run([engine, "-Tpng", "-Gdpi=170", str(src), "-o", str(OUT / f"{name}.png")], check=True)


def boxes_figure(name: str, title: str, rows: list[list[tuple[str, str]]]) -> None:
    """Figura de bloques apilados. Cada bloque es (texto, color_hex)."""
    fig, ax = plt.subplots(figsize=(10, 1.35 * len(rows) + 0.7))
    ax.set_xlim(0, 10); ax.set_ylim(0, len(rows) * 1.25 + 0.7); ax.axis("off")
    ax.text(5, len(rows) * 1.25 + 0.48, title, ha="center", va="center",
            fontsize=14, weight="bold", color=COLORS["navy"])
    for r, row in enumerate(rows):
        y = (len(rows) - r - 1) * 1.25 + 0.15
        width = 9.4 / len(row)
        for c, (text, color) in enumerate(row):
            x = 0.3 + c * width
            patch = FancyBboxPatch((x, y), width - 0.16, 0.95,
                                   boxstyle="round,pad=0.03,rounding_size=0.08",
                                   facecolor=color, edgecolor=COLORS["navy"], linewidth=1.1)
            ax.add_patch(patch)
            ax.text(x + (width - 0.16) / 2, y + 0.475, "\n".join(textwrap.wrap(text, 24)),
                    ha="center", va="center", fontsize=9, color=COLORS["navy"], weight="bold")
    save(fig, name)


def sequence(name: str, title: str, actors: list[str], messages: list[tuple[int, int, str, str]]) -> None:
    fig_w = max(9, len(actors) * 1.85)
    fig, ax = plt.subplots(figsize=(fig_w, max(6, len(messages) * 0.48 + 1.4)))
    ax.set_xlim(-0.5, len(actors) - 0.5); ax.set_ylim(-len(messages) - 1.1, 1.3); ax.axis("off")
    ax.text((len(actors)-1)/2, 1.05, title, ha="center", fontsize=13, weight="bold", color=COLORS["navy"])
    xs = list(range(len(actors)))
    for i, actor in enumerate(actors):
        ax.add_patch(FancyBboxPatch((i-0.60, 0.35), 1.2, 0.48, boxstyle="round,pad=0.03",
                                    facecolor=COLORS["cyan"], edgecolor=COLORS["navy"]))
        ax.text(i, 0.59, "\n".join(textwrap.wrap(actor, 18)), ha="center", va="center", fontsize=8, weight="bold")
        ax.plot([i, i], [-len(messages)-0.65, 0.35], ls="--", lw=0.8, color=COLORS["gray"])
    for n, (src, dst, label, kind) in enumerate(messages, 1):
        y = -n * 0.82
        dashed = kind == "return"
        color = COLORS["red"] if kind == "alt" else COLORS["blue"]
        ax.add_patch(FancyArrowPatch((xs[src], y), (xs[dst], y), arrowstyle="-|>", mutation_scale=11,
                                     lw=1.05, color=color, linestyle="--" if dashed else "-"))
        ax.text((xs[src]+xs[dst])/2, y+0.13, f"{n}. {label}", ha="center", va="bottom", fontsize=7.8,
                bbox=dict(facecolor="white", edgecolor="none", pad=0.5))
    save(fig, name)


def make_cover_logo() -> None:
    src = BASE / "recursos-guia" / "guia-01.png"
    if not src.exists():
        return
    im = Image.open(src).convert("RGB")
    # Escudo central de la portada aportada por el usuario, sin texto de la guía.
    logo = im.crop((342, 300, 622, 642))
    logo.save(OUT / "logo_unifranz.png")


def conceptual_figures() -> None:
    dot("fig01_arbol_problema", f'''
      labelloc="b"; label="Árbol del problema: fragmentación de la ciberseguridad de laboratorio";
      causes [shape=box, fillcolor="{COLORS['cream']}", label="Causas\\n• Herramientas aisladas\\n• Datos y formatos heterogéneos\\n• Revisión manual y reactiva\\n• Escasa trazabilidad de decisiones"];
      root [shape=box, fillcolor="{COLORS['rose']}", label="PROBLEMA CENTRAL\\nDetección y análisis de amenazas fragmentados,\\ncon limitada priorización y seguimiento"];
      effects [shape=box, fillcolor="{COLORS['mint']}", label="Efectos\\n• Alertas dispersas y duplicadas\\n• Respuesta tardía\\n• Difícil auditoría\\n• Aprendizaje sin evidencia integrada"];
      causes -> root [dir=back, arrowhead=none]; root -> effects [arrowhead=none];
      {{rank=same; causes; root; effects;}}
    ''', engine="neato")
    boxes_figure("fig02_alcance", "Alcance funcional del prototipo SIC-ML", [
        [("ENTRADAS AUTORIZADAS\nFlujos EVE · MQTT · URL/.eml · HTTP propio", COLORS["cyan"])],
        [("IDS + ML", COLORS["mint"]), ("IoT SEGURO", COLORS["mint"]),
         ("ANTI-PHISHING", COLORS["mint"]), ("AUDITORÍA WEB", COLORS["mint"])],
        [("NÚCLEO COMÚN\nNormalización · puntuación · políticas · trazabilidad", COLORS["cream"])],
        [("SALIDAS\nDashboard · alertas · informes · eventos sicml.event.v1", COLORS["cyan"])],
    ])
    boxes_figure("fig03_matriz_consistencia", "Cadena de consistencia de la investigación", [
        [("Problema\nInformación dispersa y análisis heterogéneo", COLORS["rose"]),
         ("Objetivo general\nIntegrar y evaluar un prototipo defensivo", COLORS["cream"]),
         ("Resultado\nEvidencia reproducible y eventos unificados", COLORS["mint"])],
    ])
    dot("fig04_scrum_ciclo", f'''
      label="Ciclo de trabajo Scrum aplicado a SIC-ML";
      node [shape=box, width=2.0];
      pb [fillcolor="{COLORS['cyan']}", label="Product Backlog\\npriorizado"];
      plan [fillcolor="{COLORS['cream']}", label="Sprint Planning\\nobjetivo y selección"];
      sprint [fillcolor="{COLORS['mint']}", label="Sprint de 2 semanas\\nDiseño · código · pruebas"];
      daily [shape=ellipse, fillcolor="white", label="Daily Scrum\\n15 minutos"];
      inc [fillcolor="{COLORS['cyan']}", label="Incremento\\npotencialmente demostrable"];
      review [fillcolor="{COLORS['cream']}", label="Sprint Review\\nvalidación con tutor"];
      retro [fillcolor="{COLORS['rose']}", label="Retrospectiva\\nmejora del proceso"];
      pb -> plan -> sprint -> inc -> review -> retro -> pb;
      sprint -> daily -> sprint;
      review -> pb [label="retroalimentación", constraint=false];
    ''')
    boxes_figure("fig05_scrum_roles", "Roles, eventos y artefactos de Scrum", [
        [("ROLES\nProduct Owner: valor y prioridad\nScrum Master: proceso e impedimentos\nEquipo: incremento y calidad", COLORS["cyan"])],
        [("EVENTOS\nSprint · Planning · Daily · Review · Retrospective", COLORS["cream"])],
        [("ARTEFACTOS\nProduct Backlog → Sprint Backlog → Incremento\nCompromisos: Product Goal · Sprint Goal · DoD", COLORS["mint"])],
    ])
    fig, ax = plt.subplots(figsize=(11, 4.8))
    tasks = [("S1 · Base y visibilidad ELK", 0, 2), ("S2 · Pipeline IDS y modelos", 2, 2),
             ("S3 · Inferencia y panel ML", 4, 2), ("S4 · IoT seguro y gateway", 6, 2),
             ("S5 · Phishing, correo y auditoría", 8, 2), ("S6 · Integración y defensa", 10, 2)]
    for i, (label, start, duration) in enumerate(tasks):
        ax.barh(i, duration, left=start, height=0.58, color=COLORS["blue"] if i % 2 == 0 else COLORS["green"])
        ax.text(start + duration/2, i, f"S{i+1}", va="center", ha="center", color="white", weight="bold", fontsize=9)
    ax.set_yticks(range(len(tasks)), [label for label, _, _ in tasks], fontsize=8)
    ax.set_xticks(range(0, 13, 2)); ax.set_xlabel("Semana del proyecto")
    ax.invert_yaxis(); ax.grid(axis="x", alpha=.2); ax.set_title("Plan de referencia: seis sprints de dos semanas", weight="bold", color=COLORS["navy"])
    for spine in ax.spines.values(): spine.set_visible(False)
    save(fig, "fig06_plan_sprints")


def use_case_figures() -> None:
    dot("fig07_casos_uso_general", f'''
      label="Diagrama general de casos de uso"; rankdir=LR; newrank=true;
      node [shape=ellipse, fillcolor="white", width=2.1];
      admin [shape=box, fillcolor="{COLORS['cream']}", label="Administrador"];
      analyst [shape=box, fillcolor="{COLORS['cream']}", label="Analista"];
      viewer [shape=box, fillcolor="{COLORS['cream']}", label="Visualizador"];
      node [shape=ellipse];
      auth [label="Autenticarse y\\nconsultar panel"];
      ids [label="Clasificar flujo y\\nconsultar modelos"];
      iot [label="Supervisar nodos\\ny telemetría segura"];
      url [label="Analizar URL y\\nregistrar veredicto"];
      email [label="Analizar correo .eml\\ny crear alerta"];
      report [label="Generar informes y\\nconsultar auditoría"];
      users [label="Administrar usuarios,\\nroles y borrado físico"];
      admin -> auth [arrowhead=none]; analyst -> auth [arrowhead=none]; viewer -> auth [arrowhead=none];
      analyst -> ids [arrowhead=none]; analyst -> iot [arrowhead=none]; analyst -> url [arrowhead=none]; analyst -> email [arrowhead=none];
      analyst -> report [arrowhead=none]; admin -> report [arrowhead=none]; admin -> users [arrowhead=none];
      viewer -> ids [arrowhead=none, style=dashed, label="solo lectura"];
    ''')
    modules = [
        ("fig08_cu_identidad", "CU-01 · Identidad, roles y administración", "Administrador", ["Iniciar/cerrar sesión", "Crear y editar usuarios", "Restablecer credenciales", "Aplicar borrado lógico/físico", "Consultar auditoría"]),
        ("fig09_cu_ids", "CU-02 · Detección de intrusiones y modelos", "Analista", ["Enviar evento EVE/features", "Clasificar normal/ataque", "Consultar estado del modelo", "Revisar métricas oficiales", "Consultar alertas IDS"]),
        ("fig10_cu_iot", "CU-03 · Telemetría IoT protegida", "Nodo ESP32 / Gateway", ["Cifrar telemetría AES-CCM", "Firmar sobre blob cifrado", "Validar nonce y frecuencia", "Rechazar mensajes inválidos", "Publicar evento IoT"]),
        ("fig11_cu_phishing", "CU-04 · Análisis anti-phishing", "Analista", ["Analizar una URL", "Subir archivo .eml", "Extraer y desofuscar enlaces", "Puntuar URLs del cuerpo", "Consolidar veredicto global"]),
        ("fig12_cu_eventos", "CU-05 · Gestión de eventos y alertas", "Servicio de análisis", ["Normalizar sicml.event.v1", "Publicar en Elasticsearch", "Registrar alerta PostgreSQL", "Aplicar severidad por score", "Conservar trazabilidad"]),
        ("fig13_cu_reportes", "CU-06 · Informes y control histórico", "Analista / Administrador", ["Consultar historial", "Filtrar por módulo/riesgo", "Generar informe", "Exportar resultados", "Restaurar registros"]),
    ]
    for name, title, actor, cases in modules:
        nodes = [f'cu{i} [shape=ellipse, fillcolor="white", label="{case}"];' for i, case in enumerate(cases)]
        edges = " ".join(f"a -> cu{i} [arrowhead=none];" for i in range(len(cases)))
        dot(name, f'label="{title}"; rankdir=LR; a [shape=box, fillcolor="{COLORS["cream"]}", label="{actor}"]; {" ".join(nodes)} {edges}')


def architecture_figures() -> None:
    dot("fig14_contexto", f'''
      label="Vista de contexto del sistema (C4 nivel 1)"; rankdir=LR;
      user [shape=box, fillcolor="{COLORS['cream']}", label="Personas\\nAdmin · Analista · Viewer"];
      sic [shape=box, fillcolor="{COLORS['cyan']}", label="SIC-ML\\nCentro integrado de ciberseguridad defensiva"];
      nodes [shape=box, label="Nodos ESP32\\nTelemetría protegida"];
      mail [shape=box, label="Correos y URLs\\nArchivos .eml / dominios"];
      net [shape=box, label="Suricata / NSL-KDD\\nEventos y flujos de red"];
      es [shape=box, label="Elasticsearch / Kibana\\nBúsqueda y visualización"];
      pg [shape=box, label="PostgreSQL\\nHistorial y alertas"];
      user -> sic [label="HTTPS · interactúa"]; nodes -> sic [label="MQTT · publica"];
      mail -> sic [label="Analiza"]; net -> sic [label="EVE / features"];
      sic -> es [label="Eventos normalizados"]; sic -> pg [label="Persistencia SQL"];
    ''')
    dot("fig15_contenedores", f'''
      label="Vista de contenedores del prototipo (C4 nivel 2)"; newrank=true;
      subgraph cluster_web {{ label="Aplicación web"; color="{COLORS['blue']}";
        ui [fillcolor="{COLORS['cyan']}", label="Next.js 15 + React 19\\nUI y rutas API :3000"];
        db [label="PostgreSQL :5432\\nDrizzle / SQL"];
        ui -> db [label="lee/escribe"];
      }}
      subgraph cluster_analysis {{ label="Servicios de análisis"; color="{COLORS['green']}";
        ids [fillcolor="{COLORS['mint']}", label="FastAPI IDS :8088\\n/classify · /health/models"];
        ph [fillcolor="{COLORS['mint']}", label="FastAPI Phishing :8089\\n/check-url · /analyze-email"];
        gw [fillcolor="{COLORS['mint']}", label="Gateway IoT\\nHMAC · AES-CCM · anti-replay"];
      }}
      subgraph cluster_obs {{ label="Visibilidad"; color="{COLORS['amber']}";
        es [fillcolor="{COLORS['cream']}", label="Elasticsearch :9200"];
        kb [label="Kibana :5601"];
        es -> kb;
      }}
      mqtt [label="Mosquitto MQTT :1883"];
      suri [label="Suricata + Filebeat"];
      ui -> ids [label="HTTP / estado"]; ui -> ph [label="HTTP / análisis"];
      ids -> es; ph -> es; gw -> es; suri -> es [label="EVE JSON"];
      mqtt -> gw [label="sensores protegidos"]; ph -> db [label="alertas, opcional"];
    ''')
    dot("fig16_componentes_phishing", f'''
      label="Componentes del subsistema anti-phishing"; rankdir=TB;
      route [fillcolor="{COLORS['cyan']}", label="Adaptador web\\napp/api/phishing/email"];
      api [fillcolor="{COLORS['cyan']}", label="Adaptador HTTP\\nphishing/api.py"];
      app [fillcolor="{COLORS['cream']}", label="Caso de uso\\nanalyze_email.analyze_email()"];
      headers [label="Autenticación\\ncheck_headers"];
      extract [label="Extracción y normalización\\nextract_urls"];
      score [label="Clasificación\\nurl_scoring.score_url()"];
      event [label="Evento y publicación\\nevents.build_event/publish_event"];
      model [label="Artefactos ML\\nurl_clf.joblib + blocklist"];
      stores [label="ES sicml-events\\nPostgreSQL alerts/scans"];
      route -> api -> app; app -> headers; app -> extract; app -> score;
      score -> model; app -> event; event -> stores;
    ''')
    dot("fig17_componentes_ids", f'''
      label="Componentes del subsistema IDS"; rankdir=TB;
      input [fillcolor="{COLORS['cyan']}", label="Evento EVE-like o features\\nPOST /classify"];
      api [fillcolor="{COLORS['cyan']}", label="ids.inference.service\\nValidación Pydantic"];
      vector [fillcolor="{COLORS['cream']}", label="Vectorización\\nNAMES + StandardScaler"];
      model [label="Modelo activo\\nsegún model_manifest.json"];
      norm [label="Normalización\\nseverity_from_label + wrap"];
      out [label="Resultado + score + latencia"];
      es [label="Elasticsearch\\nsicml-events (mejor esfuerzo)"];
      input -> api -> vector -> model -> norm -> out; norm -> es;
    ''')
    dot("fig18_clases_dominio", f'''
      label="Modelo conceptual del núcleo (clases y puertos)"; rankdir=LR;
      node [shape=record, fillcolor="white"];
      Analysis [label="{{Analysis|+ requestId: UUID\\l+ score: float\\l+ verdict: Verdict\\l|+ summarize()\\l}}"];
      UrlFinding [label="{{UrlFinding|+ url: URL\\l+ score: float\\l+ verdict: Verdict\\l|}}"];
      AuthResult [label="{{AuthResult|+ spf: Result\\l+ dkim: Result\\l+ dmarc: Result\\l|}}"];
      Event [label="{{SecurityEvent|+ module: Module\\l+ severity: Severity\\l+ attackType: string\\l|+ validate()\\l}}"];
      EventPort [shape=box, fillcolor="{COLORS['cream']}", label="<<interface>>\\nEventPublisher"];
      AlertPort [shape=box, fillcolor="{COLORS['cream']}", label="<<interface>>\\nAlertRepository"];
      Analysis -> UrlFinding [arrowhead=diamond, label="0..*"];
      Analysis -> AuthResult [arrowhead=diamond]; Analysis -> Event [label="genera"];
      Event -> EventPort [style=dashed, arrowhead=open]; Event -> AlertPort [style=dashed, arrowhead=open];
    ''')


def sequence_figures() -> None:
    sequence("fig19_seq_login", "Secuencia: autenticación y autorización por rol",
             ["Usuario", "Login Next.js", "API auth", "PostgreSQL", "Auditoría"], [
        (0, 1, "Credenciales", "call"), (1, 2, "POST /api/auth/login", "call"),
        (2, 3, "Buscar perfil activo y verificar bcrypt", "call"), (3, 2, "Identidad y rol", "return"),
        (2, 4, "Registrar acceso", "call"), (2, 1, "Cookie sic_user (HttpOnly)", "return"),
        (1, 0, "Redirigir según rol; ocultar acciones no permitidas", "return")])
    sequence("fig20_seq_url", "Secuencia: análisis y persistencia de una URL",
             ["Analista", "Next API", "FastAPI :8089", "Clasificador", "PostgreSQL"], [
        (0, 1, "POST /api/phishing {url}", "call"), (1, 2, "Validar sesión/rol + POST /check-url", "call"),
        (2, 3, "Features + blocklist + modelo + reglas", "call"), (3, 2, "Score, fuente y veredicto", "return"),
        (2, 1, "Respuesta explicable", "return"), (1, 4, "INSERT scans + audit_logs", "call"),
        (1, 0, "Veredicto, score e historial", "return")])
    sequence("fig21_seq_email", "Secuencia: análisis integral de correo .eml",
             ["Analista", "Web/API", "analyze_email", "Cabeceras/URLs", "Eventos/DB"], [
        (0, 1, "Subir .eml (máx. 10 MB)", "call"), (1, 2, "BytesParser + timeout 20 s", "call"),
        (2, 3, "SPF/DKIM/DMARC y coherencia", "call"), (3, 2, "Resultados de autenticación", "return"),
        (2, 3, "Extraer, desofuscar y puntuar URLs", "call"), (3, 2, "Hallazgos individuales", "return"),
        (2, 1, "Score global, veredicto y resumen", "return"), (1, 4, "Si suspicious/phish: evento + alerta", "call"),
        (1, 4, "Guardar scans + auditoría", "call"), (1, 0, "Presentar análisis y acciones", "return")])
    sequence("fig22_seq_ids", "Secuencia: clasificación de un evento de red",
             ["Suricata/Cliente", "FastAPI IDS", "Vectorizador", "Modelo ML", "Elasticsearch"], [
        (0, 1, "POST /classify (EVE/features)", "call"), (1, 2, "Ordenar features y escalar", "call"),
        (2, 3, "Matriz de características", "call"), (3, 2, "Etiqueta + probabilidad", "return"),
        (2, 1, "Resultado de inferencia", "return"), (1, 4, "Indexar sicml.event.v1", "call"),
        (4, 1, "Indexado o error contenido", "return"), (1, 0, "Evento + score + within_5s", "return")])
    sequence("fig23_seq_iot", "Secuencia: telemetría IoT con validación criptográfica",
             ["ESP32", "Mosquitto", "Gateway", "Validadores", "Elasticsearch"], [
        (0, 1, "Publicar {node, nonce, blob, hmac}", "call"), (1, 2, "Entregar mensaje MQTT", "call"),
        (2, 3, "Verificar HMAC-SHA256", "call"), (3, 2, "MAC válido", "return"),
        (2, 3, "Comprobar nonce y frecuencia", "call"), (3, 2, "Sin replay / bajo umbral", "return"),
        (2, 3, "Descifrar AES-128-CCM", "call"), (3, 2, "Payload JSON", "return"),
        (2, 4, "Publicar evento aceptado/rechazado", "call"), (2, 0, "Estado por log (sin respuesta MQTT)", "return")])
    sequence("fig24_seq_evento", "Secuencia: publicación normalizada de un evento",
             ["Caso de uso", "build_event", "Publicador", "Elasticsearch", "PostgreSQL"], [
        (0, 1, "Resultado suspicious/phish", "call"), (1, 2, "Evento sicml.event.v1", "call"),
        (2, 3, "Índice sicml-events", "call"), (2, 4, "INSERT alerts en paralelo", "call"),
        (3, 2, "ID o error (no invalida análisis)", "return"), (4, 2, "alert_id o error", "return"),
        (2, 0, "Estado por destino", "return"), (0, 0, "Registrar duración y request_id", "call")])


def state_package_figures() -> None:
    dot("fig25_estado_email", f'''
      label="Máquina de estados: análisis de correo"; rankdir=LR;
      node [shape=box]; start [shape=point, width=.15]; end [shape=doublecircle, width=.18, label=""];
      rec [label="Recibido"]; val [label="Validado\\ntamaño/tipo/cabeceras"]; proc [label="En análisis"];
      done [fillcolor="{COLORS['mint']}", label="Completado"]; clean [label="clean\\nsin evento"];
      risky [fillcolor="{COLORS['cream']}", label="suspicious / phish"]; pub [label="Evento publicado\\no degradado informado"];
      err [fillcolor="{COLORS['rose']}", label="Rechazado\\n400/413/415/422/504"];
      start -> rec -> val -> proc -> done; rec -> err [label="inválido"]; val -> err [label="inválido"];
      proc -> err [label="timeout/error"]; done -> clean; done -> risky; risky -> pub -> end; clean -> end; err -> end;
    ''')
    dot("fig26_estado_alerta", f'''
      label="Máquina de estados: persistencia y borrado de una alerta"; rankdir=LR;
      start [shape=point, width=.15]; node [shape=box];
      active [fillcolor="{COLORS['mint']}", label="Activa\\nis_active=true"];
      soft [fillcolor="{COLORS['cream']}", label="Eliminada lógicamente\\ndeleted_at ≠ NULL · is_active=false"];
      restored [label="Restaurada\\ndeleted_at=NULL · is_active=true"];
      purged [fillcolor="{COLORS['rose']}", label="Eliminada físicamente\\nsolo administrador"];
      end [shape=doublecircle, width=.18, label=""];
      start -> active [label="INSERT"]; active -> soft [label="soft_delete"];
      soft -> restored [label="restore"]; restored -> active [label="consulta visible"];
      soft -> purged [label="hard_delete + confirmación"]; purged -> end;
    ''')
    dot("fig27_paquetes", f'''
      label="Diagrama de paquetes por capas y dependencias permitidas"; rankdir=TB;
      subgraph cluster_pres {{ label="PRESENTACIÓN"; color="{COLORS['blue']}";
        ui [fillcolor="{COLORS['cyan']}", label="components/\\napp/(dashboard)"];
        routes [fillcolor="{COLORS['cyan']}", label="app/api/*/route.ts"];
      }}
      subgraph cluster_app {{ label="APLICACIÓN"; color="{COLORS['green']}";
        use [fillcolor="{COLORS['mint']}", label="Casos de uso\\nanalyze_email · classify · audit"];
        ports [fillcolor="{COLORS['cream']}", label="Puertos\\nEventPublisher · Repositorios"];
      }}
      subgraph cluster_dom {{ label="DOMINIO"; color="{COLORS['purple']}";
        core [fillcolor="{COLORS['light']}", label="Entidades y políticas\\nVerdict · SecurityEvent · Severity"];
      }}
      subgraph cluster_infra {{ label="INFRAESTRUCTURA"; color="{COLORS['amber']}";
        adapters [fillcolor="{COLORS['cream']}", label="Adaptadores\\nPostgreSQL · ES · MQTT · Joblib"];
        ext [label="Servicios externos\\ny modelos serializados"];
      }}
      ui -> routes -> use; use -> core; use -> ports; ports -> core [arrowhead=none];
      adapters -> ports [style=dashed, arrowhead=open]; adapters -> ext;
    ''')
    dot("fig28_navegacion", f'''
      label="Mapa navegacional de SIC-ML Web"; rankdir=TB;
      login [fillcolor="{COLORS['cyan']}", label="/login · /register"];
      dash [fillcolor="{COLORS['mint']}", label="/dashboard\\nResumen operativo"];
      alerts [label="/alerts"]; devices [label="/devices"]; phishing [label="/phishing"];
      models [label="/models"]; reports [label="/reports"]; audit [label="/audit"];
      team [label="/equipo\\nsolo admin"]; settings [label="/settings"];
      login -> dash; dash -> alerts; dash -> devices; dash -> phishing; dash -> models;
      dash -> reports; dash -> audit; dash -> team; dash -> settings;
      phishing -> phurl [label="Analizar URL"]; phishing -> phemail [label="Analizar .eml"];
      phemail -> alertaction [label="Crear alerta / historial"];
      alerts -> reports [label="Incluir en informe"];
    ''')
    dot("fig29_despliegue", f'''
      label="Diagrama de despliegue del laboratorio"; rankdir=LR; newrank=true;
      subgraph cluster_client {{ label="Estación del analista"; color="{COLORS['blue']}";
        browser [shape=box3d, fillcolor="{COLORS['cyan']}", label="Navegador\\nHTTPS/HTTP"];
      }}
      subgraph cluster_host {{ label="Host de laboratorio"; color="{COLORS['green']}";
        web [shape=component, label="Next.js :3000"];
        ids [shape=component, label="IDS FastAPI :8088"];
        ph [shape=component, label="Phishing FastAPI :8089"];
        pg [shape=cylinder, label="PostgreSQL :5432"];
        es [shape=cylinder, label="Elasticsearch :9200"];
        kb [shape=component, label="Kibana :5601"];
        gw [shape=component, label="Gateway Python"];
        mqtt [shape=component, label="Mosquitto :1883"];
      }}
      esp [shape=box3d, label="ESP32 + sensores\\nWi-Fi laboratorio"];
      browser -> web; web -> ids; web -> ph; web -> pg; ids -> es; ph -> es; ph -> pg;
      es -> kb; esp -> mqtt [label="MQTT"]; mqtt -> gw; gw -> es;
    ''')


def layered_hexagonal_figures() -> None:
    boxes_figure("fig30_capas", "Arquitectura lógica por capas", [
        [("1 · PRESENTACIÓN\nReact · App Router · panel y formularios", COLORS["cyan"])],
        [("2 · ADAPTADORES DE ENTRADA\nNext Route Handlers · FastAPI · MQTT subscriber", COLORS["light"])],
        [("3 · APLICACIÓN\nCasos de uso · orquestación · validación · transacciones", COLORS["mint"])],
        [("4 · DOMINIO\nVeredictos · severidad · evento · reglas de seguridad", COLORS["cream"])],
        [("5 · INFRAESTRUCTURA\nPostgreSQL · Elasticsearch · modelos · MQTT · SMTP", COLORS["rose"])],
    ])
    fig, ax = plt.subplots(figsize=(10, 9)); ax.set_xlim(-5.2, 5.2); ax.set_ylim(-5.1, 5.1); ax.axis("off")
    ax.text(0, 4.85, "Arquitectura hexagonal: el dominio no conoce los adaptadores", ha="center", fontsize=14, weight="bold", color=COLORS["navy"])
    def hexagon(radius, color, edge, lw=1.5):
        pts = [(radius*np.cos(np.pi/6+i*np.pi/3), radius*np.sin(np.pi/6+i*np.pi/3)) for i in range(6)]
        ax.add_patch(Polygon(pts, closed=True, facecolor=color, edgecolor=edge, lw=lw))
    hexagon(4.35, COLORS["light"], COLORS["blue"]); hexagon(3.15, COLORS["mint"], COLORS["green"]); hexagon(1.85, COLORS["cream"], COLORS["amber"])
    ax.text(0, 0.45, "DOMINIO", ha="center", weight="bold", fontsize=13, color=COLORS["navy"])
    ax.text(0, -0.05, "SecurityEvent · Verdict · Severity\nReglas de score y autenticación\nEntidades de análisis", ha="center", va="center", fontsize=9)
    ax.text(0, 2.47, "APLICACIÓN + PUERTOS", ha="center", weight="bold", color=COLORS["navy"])
    ax.text(0, -2.43, "AnalyzeUrl · AnalyzeEmail · ClassifyFlow\nEventPublisher · AlertRepository · ModelGateway", ha="center", fontsize=8)
    adapters = [(-4.75, 2.6, "Next.js / FastAPI\nHTTP (entrada)"), (3.15, 2.6, "React / Kibana\nPresentación"),
                (-4.75, -2.8, "MQTT / ESP32\nTelemetría"), (3.15, -2.8, "PostgreSQL / ES\nPersistencia"),
                (-1.15, -4.65, "Joblib / datasets\nModelos ML"), (-1.15, 3.72, "Suricata / Filebeat\nEventos de red")]
    for x, y, label in adapters:
        ax.add_patch(FancyBboxPatch((x, y), 2.05, .82, boxstyle="round,pad=.05", facecolor="white", edgecolor=COLORS["navy"]))
        ax.text(x+1.025, y+.41, label, ha="center", va="center", fontsize=8)
        cx, cy = x+1.025, y+.41
        ax.add_patch(FancyArrowPatch((cx, cy), (cx*.70, cy*.70), arrowstyle="<|-|>", mutation_scale=10, color=COLORS["blue"]))
    ax.text(0, -4.65, "Regla de dependencia: afuera → adentro", ha="center", fontsize=9, style="italic", color=COLORS["gray"])
    save(fig, "fig31_hexagonal")
    dot("fig32_puertos_adaptadores", f'''
      label="Contratos de puertos y adaptadores del núcleo"; rankdir=LR;
      use [fillcolor="{COLORS['mint']}", label="Casos de uso\\nAnalyzeEmail · ClassifyFlow"];
      subgraph cluster_ports {{ label="Puertos (interfaces)"; color="{COLORS['amber']}";
        model [shape=box, fillcolor="{COLORS['cream']}", label="UrlClassifier\\nscore(url): UrlResult"];
        event [shape=box, fillcolor="{COLORS['cream']}", label="EventPublisher\\npublish(event): Report"];
        alerts [shape=box, fillcolor="{COLORS['cream']}", label="AlertRepository\\nsave(event): AlertId"];
      }}
      subgraph cluster_adapters {{ label="Adaptadores reemplazables"; color="{COLORS['blue']}";
        rf [label="SklearnUrlClassifier"]; rf2 [label="RulesUrlClassifier"];
        es [label="ElasticsearchPublisher"]; log [label="LogPublisher (pruebas)"];
        pg [label="PostgresAlertRepository"]; mem [label="InMemoryRepository (pruebas)"];
      }}
      use -> model; use -> event; use -> alerts;
      rf -> model [style=dashed, arrowhead=open]; rf2 -> model [style=dashed, arrowhead=open];
      es -> event [style=dashed, arrowhead=open]; log -> event [style=dashed, arrowhead=open];
      pg -> alerts [style=dashed, arrowhead=open]; mem -> alerts [style=dashed, arrowhead=open];
    ''')


def data_ml_figures() -> None:
    dot("fig33_modelo_datos", f'''
      label="Modelo entidad–relación simplificado de PostgreSQL"; rankdir=LR;
      node [shape=record, fontsize=8, fillcolor="white"];
      profiles [fillcolor="{COLORS['cyan']}", label="{{profiles|PK id: uuid\\lemail: text (único)\\lrole: user_role\\ldeleted_at: timestamptz\\lis_active: bool\\l}}"];
      devices [label="{{devices|PK id: uuid\\lnode_id: text (único)\\lstatus: device_status\\lFK owner_id: uuid\\lmetadata: jsonb\\l}}"];
      alerts [label="{{alerts|PK id: uuid\\lmodule / attack_type\\lseverity: alert_severity\\lscore: double\\lFK created_by: uuid\\lpayload: jsonb\\l}}"];
      scans [label="{{scans|PK id: uuid\\ltarget_url / scan_type\\lstatus / risk_level\\lFK created_by: uuid\\lfindings: jsonb\\l}}"];
      models [label="{{models|PK id: uuid\\lname / version / algorithm\\lmetrics: jsonb\\lis_deployed: bool\\lFK created_by: uuid\\l}}"];
      reports [label="{{reports|PK id: uuid\\lreport_type / summary\\lcontent: jsonb\\lFK created_by: uuid\\l}}"];
      audit [fillcolor="{COLORS['cream']}", label="{{audit_logs|PK id: uuid\\lFK actor_id: uuid\\laction / entity_table\\lentity_id: uuid\\ldetails: jsonb\\lcreated_at: timestamptz\\l}}"];
      profiles -> devices [label="1 : 0..*", arrowhead=crow]; profiles -> alerts [label="1 : 0..*", arrowhead=crow];
      profiles -> scans [label="1 : 0..*", arrowhead=crow]; profiles -> models [label="1 : 0..*", arrowhead=crow];
      profiles -> reports [label="1 : 0..*", arrowhead=crow]; profiles -> audit [label="1 : 0..*", arrowhead=crow];
    ''')
    dot("fig34_normalizacion", f'''
      label="Flujo de normalización y persistencia de eventos"; rankdir=LR;
      ids [label="IDS\\nclassify"]; iot [label="IoT\\nsensor/validación"]; ph [label="Phishing\\nemail_analysis"]; web [label="Web\\nmisconfig"];
      schema [shape=hexagon, fillcolor="{COLORS['cream']}", label="sicml.event.v1\\nJSON Schema"];
      es [shape=cylinder, label="Elasticsearch\\nsicml-events"];
      pg [shape=cylinder, label="PostgreSQL\\nalerts / scans"];
      dash [fillcolor="{COLORS['cyan']}", label="Dashboard\\nalertas e informes"];
      ids -> schema; iot -> schema; ph -> schema; web -> schema; schema -> es; schema -> pg; es -> dash; pg -> dash;
    ''')
    boxes_figure("fig35_pipeline_ids", "Pipeline reproducible de Machine Learning para IDS", [
        [("KDDTrain+\n41 atributos + etiqueta", COLORS["cyan"]), ("KDDTest+\nPrueba oficial reservada", COLORS["cyan"])],
        [("Limpieza\nDuplicados y normal → attack/normal", COLORS["light"]),
         ("Codificación\nOne-hot + StandardScaler", COLORS["light"]),
         ("División interna\n70% train · 15% val · 15% test", COLORS["light"])],
        [("Random Forest\nBúsqueda CV", COLORS["mint"]), ("Linear SVM\nBaseline lineal", COLORS["mint"]),
         ("MLP [64,32]\nReLU · Adam · early stopping", COLORS["mint"])],
        [("Selección\nF1 attack en validación → manifiesto\nEvaluación externa separada", COLORS["cream"])],
    ])
    boxes_figure("fig36_pipeline_phishing", "Pipeline de análisis anti-phishing de correo", [
        [("Archivo .eml\nValidación de tamaño, tipo y cabeceras", COLORS["cyan"])],
        [("Autenticación\nSPF · DKIM · DMARC · dominios", COLORS["light"]),
         ("Contenido\nBytesParser · plain/HTML · QP/base64", COLORS["light"])],
        [("URLs normalizadas\nDesofuscación + deduplicación + metadatos", COLORS["mint"])],
        [("Blocklist", COLORS["cream"]), ("Random Forest\nFeatures léxicas", COLORS["cream"]), ("Reglas\nSeñales explicables", COLORS["cream"])],
        [("Decisión global\nmax(URL, autenticación) + bonificación combinada\nEvento si suspicious/phish", COLORS["rose"])],
    ])
    dot("fig37_criptografia_iot", f'''
      label="Sobre de protección de telemetría IoT"; rankdir=TB;
      plain [label="JSON sensor\\ntemperatura · humedad · movimiento"];
      nonce [label="Nonce de 12 bytes\\nanti-replay"];
      aes [shape=component, fillcolor="{COLORS['mint']}", label="AES-128-CCM\\ntag de 16 bytes"];
      hmac [shape=component, fillcolor="{COLORS['cream']}", label="HMAC-SHA256\\nsobre nonce+ciphertext+tag"];
      mqtt [fillcolor="{COLORS['cyan']}", label="MQTT JSON\\nnode · nonce · blob(hex) · hmac"];
      plain -> aes; nonce -> aes; aes -> hmac -> mqtt;
    ''')


def evidence_figures() -> None:
    internal = json.loads((ROOT / "ids/ml/artifacts/metrics.json").read_text())["results"]
    official = json.loads((ROOT / "ids/ml/artifacts/official_test_metrics.json").read_text())["results"]
    models = [("random_forest", "Random Forest"), ("svm_linear", "SVM lineal"), ("neural_net", "MLP")]
    x = np.arange(len(models)); width = .34
    fi = [internal[k]["f1"] for k, _ in models]; fo = [official[k]["f1_attack"] for k, _ in models]
    fig, ax = plt.subplots(figsize=(9, 4.8))
    b1 = ax.bar(x-width/2, fi, width, label="Test interno KDDTrain+ (F1)", color=COLORS["blue"])
    b2 = ax.bar(x+width/2, fo, width, label="KDDTest+ oficial (F1 attack)", color=COLORS["amber"])
    ax.bar_label(b1, fmt="%.3f", fontsize=8); ax.bar_label(b2, fmt="%.3f", fontsize=8)
    ax.set_xticks(x, [n for _, n in models]); ax.set_ylim(0, 1.12); ax.set_ylabel("F1 de la clase ataque")
    ax.set_title("Generalización IDS: evaluación interna frente a prueba oficial", weight="bold", color=COLORS["navy"])
    ax.legend(loc="lower left"); ax.grid(axis="y", alpha=.2)
    save(fig, "fig38_metricas_ids")
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.8))
    for ax, (key, title) in zip(axes, models):
        cm = np.array(official[key]["confusion_matrix_labels_attack_normal"])
        im = ax.imshow(cm, cmap="Blues", vmin=0, vmax=cm.max())
        for i in range(2):
            for j in range(2):
                ax.text(j, i, str(cm[i, j]), ha="center", va="center", weight="bold", color="white" if cm[i,j] > cm.max()/2 else COLORS["navy"])
        ax.set_xticks([0,1], ["Ataque", "Normal"]); ax.set_yticks([0,1], ["Ataque", "Normal"])
        ax.set_xlabel("Predicción"); ax.set_ylabel("Real"); ax.set_title(title)
    fig.suptitle("Matrices de confusión sobre KDDTest+ (22 544 registros)", weight="bold", color=COLORS["navy"])
    fig.tight_layout(); save(fig, "fig39_confusion_ids")
    fig, ax = plt.subplots(figsize=(5.5, 4.5))
    cm = np.array([[83, 0], [0, 88]])
    ax.imshow(cm, cmap="Greens")
    for i in range(2):
        for j in range(2): ax.text(j, i, str(cm[i,j]), ha="center", va="center", fontsize=18, weight="bold")
    ax.set_xticks([0,1], ["legit", "phish"]); ax.set_yticks([0,1], ["legit", "phish"])
    ax.set_xlabel("Predicción"); ax.set_ylabel("Real")
    ax.set_title("Dataset sintético de laboratorio\nTest de 171 URLs · F1 = 1,000", weight="bold", color=COLORS["navy"])
    save(fig, "fig40_phishing_matriz")
    overhead = json.loads((ROOT / "iot/benchmarks/overhead.json").read_text())
    vals = [overhead["payload_plain_bytes"], overhead["payload_protected_bytes"]]
    fig, ax = plt.subplots(figsize=(7, 4.2))
    bars = ax.bar(["Sin protección", "AES-CCM + HMAC\n+ nonce + sobre JSON"], vals, color=[COLORS["blue"], COLORS["green"]], width=.55)
    ax.bar_label(bars, labels=[f"{v} bytes" for v in vals]); ax.set_ylim(0, 140); ax.set_ylabel("Tamaño del mensaje (bytes)")
    ax.set_title("Sobrecoste de tamaño medido en el simulador IoT", weight="bold", color=COLORS["navy"])
    ax.text(.5, .84, "+60 bytes (+107,1 %)\nMedición de PC; no representa latencia ESP32 extremo a extremo", transform=ax.transAxes,
            ha="center", fontsize=8, bbox=dict(facecolor=COLORS["cream"], edgecolor=COLORS["amber"]))
    save(fig, "fig41_overhead_iot")
    # Riesgos iniciales (valoración cualitativa, no mediciones).
    fig, ax = plt.subplots(figsize=(7.5, 5.4)); ax.set_xlim(.5,5.5); ax.set_ylim(.5,5.5)
    for p in range(1,6):
        for i in range(1,6):
            value=p*i; color=COLORS["mint"] if value<=4 else COLORS["cream"] if value<=9 else COLORS["rose"]
            ax.add_patch(Rectangle((p-.5,i-.5),1,1,facecolor=color,edgecolor="white"))
            ax.text(p,i,str(value),ha="center",va="center",color=COLORS["gray"],fontsize=8)
    risks = {"R1 Dataset no representativo":(4,5),"R2 Alcance excesivo":(4,4),"R3 Hardware no disponible":(3,3),
             "R4 Falsos positivos":(4,3),"R5 Caída de ES/DB":(3,4),"R6 Exposición de secretos":(2,5)}
    for n,(p,i) in enumerate(risks.values(),1): ax.text(p,i,f"R{n}",ha="center",va="center",weight="bold",color=COLORS["navy"])
    ax.set_xticks(range(1,6),["1\nRara","2\nImprobable","3\nPosible","4\nProbable","5\nCasi segura"])
    ax.set_yticks(range(1,6),["1 Menor","2 Bajo","3 Moderado","4 Alto","5 Crítico"])
    ax.set_xlabel("Probabilidad"); ax.set_ylabel("Impacto"); ax.set_title("Matriz inicial de riesgos del proyecto", weight="bold", color=COLORS["navy"])
    save(fig, "fig42_riesgos")
    fig, ax = plt.subplots(figsize=(8,5)); ax.axis("off"); ax.set_xlim(0,10); ax.set_ylim(0,7)
    levels=[(2.6,3.8,4.8,1.0,"E2E y aceptación\nFlujos de laboratorio",COLORS["cream"]),
            (1.8,2.4,6.4,1.0,"Integración\nAPI + DB + publicación",COLORS["mint"]),
            (1.0,1.0,8.0,1.0,"Unitarias\nExtracción · score · eventos · validación",COLORS["cyan"])]
    for x,y,w,h,label,color in levels:
        ax.add_patch(Rectangle((x,y),w,h,facecolor=color,edgecolor=COLORS["navy"]))
        ax.text(x+w/2,y+h/2,label,ha="center",va="center",weight="bold")
    ax.text(5,6.3,"Estrategia de pruebas del prototipo",ha="center",fontsize=14,weight="bold",color=COLORS["navy"])
    ax.text(5,.35,"Base automatizada rápida; validación E2E con servicios controlados y evidencias",ha="center",fontsize=9)
    save(fig,"fig43_piramide_pruebas")


def main() -> None:
    make_cover_logo(); conceptual_figures(); use_case_figures(); architecture_figures()
    sequence_figures(); state_package_figures(); layered_hexagonal_figures()
    data_ml_figures(); evidence_figures()
    print(f"Generadas {len(list(OUT.glob('*.png')))} figuras en {OUT}")


if __name__ == "__main__":
    main()
