#!/usr/bin/env python3
"""Genera diagramas originales, legibles y coherentes con el alcance mínimo."""
from pathlib import Path
import subprocess
import textwrap

from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
OUT = BASE / "figuras"
OUT.mkdir(exist_ok=True)
NAVY = "#17324D"
BLUE = "#2E6F9E"
PALE = "#EAF1F5"
GREEN = "#DDEEDF"
ORANGE = "#FBE9D0"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def dot(name: str, body: str) -> None:
    source = OUT / f"{name}.dot"
    target = OUT / f"{name}.png"
    source.write_text(body, encoding="utf-8")
    subprocess.run(
        ["dot", "-Tpng", "-Gdpi=180", str(source), "-o", str(target)],
        check=True,
    )


def canvas(name: str, title: str, body: str, rankdir: str = "TB") -> None:
    dot(name, f'''digraph G {{
      graph [rankdir={rankdir}, bgcolor="white", pad="0.25", nodesep="0.42", ranksep="0.65",
             fontname="DejaVu Sans", label="{title}", labelloc="t", fontsize="22"];
      node [fontname="DejaVu Sans", fontsize="12", color="{NAVY}", fontcolor="{NAVY}",
            style="filled", fillcolor="{PALE}", penwidth="1.4", margin="0.14,0.09"];
      edge [fontname="DejaVu Sans", fontsize="10", color="{BLUE}", fontcolor="{NAVY}", penwidth="1.25"];
      {body}
    }}''')


def use_case(name: str, title: str, actor: str, actions: list[str], secondary: str | None = None) -> None:
    action_nodes = []
    links = []
    for i, action in enumerate(actions):
        action_nodes.append(f'a{i} [label="{action}", shape="ellipse", fillcolor="white", width="2.65", height="1.05"];')
        links.append(f'actor -> a{i};')
    secondary_block = ""
    if secondary:
        secondary_block = f'system [label="{secondary}", shape="component", fillcolor="{GREEN}"];\n'
        secondary_block += f'a0 -> system [style="dashed", label="invoca"];'
    canvas(name, title, f'''
      actor [label="{actor}", shape="rect", fillcolor="{ORANGE}"];
      subgraph cluster_system {{
        label="SIC-ML"; color="{BLUE}"; style="rounded"; fontname="DejaVu Sans";
        {' '.join(action_nodes)}
      }}
      {' '.join(links)}
      {secondary_block}
    ''', "LR")


def sequence(name: str, title: str, participants: list[str], messages: list[tuple[int, int, str]]) -> None:
    width = max(1600, len(participants) * 360 + 120)
    row_height = 105
    height = 250 + row_height * len(messages)
    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image)
    font = ImageFont.truetype(FONT, 24)
    small = ImageFont.truetype(FONT, 21)
    bold = ImageFont.truetype(FONT_BOLD, 31)
    participant_font = ImageFont.truetype(FONT_BOLD, 22)
    draw.text((width // 2, 38), title, font=bold, fill=NAVY, anchor="mm")
    xs = [150 + i * ((width - 300) / max(1, len(participants) - 1)) for i in range(len(participants))]
    for x, participant in zip(xs, participants):
        lines = textwrap.wrap(participant, width=18)
        box_w, box_h = 290, 80
        draw.rounded_rectangle((x - box_w / 2, 85, x + box_w / 2, 85 + box_h), radius=12, fill=PALE, outline=NAVY, width=3)
        draw.multiline_text((x, 125), "\n".join(lines), font=participant_font, fill=NAVY, anchor="mm", align="center", spacing=3)
        y = 165
        while y < height - 45:
            draw.line((x, y, x, min(y + 12, height - 45)), fill=BLUE, width=2)
            y += 22
    for idx, (source, target, label) in enumerate(messages, 1):
        y = 165 + idx * row_height
        x1, x2 = xs[source], xs[target]
        direction = 1 if x2 >= x1 else -1
        draw.line((x1, y, x2 - direction * 14, y), fill=NAVY, width=3)
        draw.polygon([(x2, y), (x2 - direction * 17, y - 8), (x2 - direction * 17, y + 8)], fill=NAVY)
        wrapped = textwrap.wrap(f"{idx}. {label}", width=max(24, int(abs(x2 - x1) / 14)))
        text_y = y - 16 - (len(wrapped) - 1) * 12
        draw.multiline_text(((x1 + x2) / 2, text_y), "\n".join(wrapped), font=small, fill=NAVY, anchor="ms", align="center", spacing=2)
    image.save(OUT / f"{name}.png", dpi=(180, 180))


def main() -> None:
    canvas("fig01_arquitectura_general", "Arquitectura general del compromiso mínimo", f'''
      subgraph cluster_input {{ label="Captura y usuarios"; color="{BLUE}"; style="rounded";
        suricata [label="Suricata\nEventos EVE JSON", shape="component"];
        users [label="Administrador\nAnalista de seguridad", shape="rect", fillcolor="{ORANGE}"];
      }}
      subgraph cluster_services {{ label="Servicios SIC-ML"; color="{BLUE}"; style="rounded";
        ingest [label="Normalización\ny validación", shape="rect"];
        ml [label="Inferencia ML\nModelo seleccionado", shape="rect"];
        web [label="Next.js + API\nUsuarios, alertas y reportes", shape="rect"];
      }}
      subgraph cluster_data {{ label="Persistencia y visualización"; color="{BLUE}"; style="rounded";
        pg [label="PostgreSQL\nUsuarios y alertas", shape="cylinder"];
        elk [label="Elasticsearch + Kibana\nEventos y observabilidad", shape="cylinder"];
      }}
      suricata -> ingest -> ml -> web;
      users -> web [label="HTTPS"];
      ingest -> elk; web -> pg; web -> elk;
    ''', "LR")
    canvas("fig02_paquetes_general", "Paquetes generales por capas", f'''
      presentation [label="presentacion\nPáginas · formularios · paneles", shape="folder"];
      application [label="aplicacion\nCasos de uso · DTO · validación", shape="folder"];
      domain [label="dominio\nAlerta · Usuario · Evento · Reporte", shape="folder"];
      infrastructure [label="infraestructura\nSuricata · ML · PostgreSQL · Elasticsearch", shape="folder"];
      security [label="seguridad\nRBAC · autenticación · auditoría", shape="folder"];
      presentation -> application -> domain;
      application -> infrastructure [label="puertos"];
      security -> presentation [style="dashed"]; security -> application [style="dashed"];
    ''')
    canvas("fig03_paquetes_ids", "Paquetes del módulo IDS con Machine Learning", f'''
      capture [label="captura\nSuricata · EVE JSON", shape="folder"];
      preprocessing [label="preprocesamiento\nLimpieza · codificación · escalado", shape="folder"];
      training [label="entrenamiento\nRandom Forest · SVM · MLP", shape="folder"];
      inference [label="inferencia\nPredicción · severidad · latencia", shape="folder"];
      publication [label="publicacion\nEvento normalizado · alerta", shape="folder"];
      artifacts [label="artefactos\nModelo · scaler · métricas", shape="folder"];
      capture -> preprocessing -> inference -> publication;
      training -> artifacts -> inference;
    ''')
    canvas("fig04_paquetes_admin", "Paquetes del módulo administrativo", f'''
      identity [label="identidad\nUsuarios · roles · sesiones", shape="folder"];
      alerts [label="alertas\nConsulta · estado · baja lógica", shape="folder"];
      reports [label="reportes\nFiltros · exportación · resumen", shape="folder"];
      audit [label="auditoria\nTrazabilidad de acciones", shape="folder"];
      persistence [label="persistencia\nRepositorios · migraciones", shape="folder"];
      identity -> audit; alerts -> audit; reports -> audit;
      identity -> persistence; alerts -> persistence; reports -> persistence;
    ''')
    canvas("fig05_scrum", "Ciclo iterativo de Scrum adaptado", f'''
      backlog [label="Product Backlog\npriorizado", shape="rect"];
      planning [label="Sprint Planning\nselección y criterios", shape="rect"];
      sprint [label="Sprint de 2 semanas\ndiseño + código + pruebas", shape="rect", fillcolor="{GREEN}"];
      review [label="Sprint Review\nincremento demostrable", shape="rect"];
      retro [label="Retrospectiva\nmejora del proceso", shape="rect"];
      backlog -> planning -> sprint -> review -> retro -> backlog;
      review -> backlog [label="retroalimentación", style="dashed"];
    ''', "LR")
    canvas("fig06_modelo_conceptual", "Modelo conceptual de datos", f'''
      user [label="USUARIO\nid_usuario\nnombre\ncorreo\nestado", shape="record", fillcolor="white"];
      role [label="ROL\nid_rol\nnombre\npermisos", shape="record", fillcolor="white"];
      event [label="EVENTO_RED\nid_evento\norigen\nfecha\npayload", shape="record", fillcolor="white"];
      alert [label="ALERTA\nid_alerta\nseveridad\nestado\nfecha_deteccion", shape="record", fillcolor="white"];
      report [label="REPORTE\nid_reporte\nperiodo\nformato\nfecha_generacion", shape="record", fillcolor="white"];
      role -> user [label="asigna", arrowhead="none"];
      event -> alert [label="origina", arrowhead="none"];
      user -> alert [label="gestiona", arrowhead="none"];
      user -> report [label="genera", arrowhead="none"];
      alert -> report [label="se agrupa en", arrowhead="none"];
    ''', "LR")
    use_case("fig07_cu_autenticar", "Caso de uso: autenticar usuario", "Usuario", ["Iniciar sesión", "Cerrar sesión", "Recuperar acceso"], "Servicio de autenticación")
    use_case("fig08_cu_usuarios", "Caso de uso: gestionar usuarios y roles", "Administrador", ["Registrar usuario", "Asignar rol", "Desactivar usuario", "Consultar auditoría"], "PostgreSQL")
    use_case("fig09_cu_ingesta", "Caso de uso: ingerir y normalizar eventos", "Suricata", ["Validar EVE JSON", "Normalizar evento", "Registrar evento"], "Elasticsearch")
    use_case("fig10_cu_deteccion", "Caso de uso: detectar y clasificar anomalías", "Servicio IDS", ["Preprocesar evento", "Clasificar tráfico", "Calcular severidad", "Generar alerta"], "Modelo ML")
    use_case("fig11_cu_alertas", "Caso de uso: gestionar alertas", "Analista de seguridad", ["Filtrar alertas", "Cambiar estado", "Aplicar baja lógica", "Revisar detalle"], "PostgreSQL")
    use_case("fig12_cu_reportes", "Caso de uso: generar reportes", "Analista de seguridad", ["Definir periodo", "Resumir métricas", "Exportar reporte"], "Módulo de reportes")
    sequence("fig13_seq_login", "Secuencia: inicio de sesión y autorización", ["Usuario", "Interfaz web", "Servicio Auth", "PostgreSQL"], [
        (0, 1, "Ingresa credenciales"), (1, 2, "Solicita autenticación"),
        (2, 3, "Verifica hash, estado y rol"), (3, 2, "Devuelve usuario y permisos"),
        (2, 1, "Emite sesión segura"), (1, 0, "Presenta panel según rol"),
    ])
    sequence("fig14_seq_ids", "Secuencia: inferencia IDS y generación de alerta", ["Suricata", "Normalizador", "Servicio ML", "API SIC-ML", "PostgreSQL"], [
        (0, 1, "Publica evento EVE JSON"), (1, 1, "Valida y transforma atributos"),
        (1, 2, "Envía vector de características"), (2, 2, "Predice clase y probabilidad"),
        (2, 3, "Devuelve resultado y latencia"), (3, 4, "Persiste alerta y auditoría"),
        (4, 3, "Confirma registro"),
    ])
    sequence("fig15_seq_alerta", "Secuencia: gestión y baja lógica de alerta", ["Analista", "Interfaz web", "API SIC-ML", "PostgreSQL"], [
        (0, 1, "Selecciona una alerta"), (1, 2, "Solicita cambio de estado"),
        (2, 2, "Valida rol y reglas de negocio"),
        (2, 3, "Actualiza estado y deleted_at si aplica"), (2, 3, "Registra acción en auditoría"),
        (3, 2, "Confirma transacción"), (2, 1, "Devuelve alerta actualizada"),
        (1, 0, "Muestra confirmación"),
    ])
    canvas("fig16_estado_alerta", "Estado: ciclo de vida de una alerta", f'''
      start [label="", shape="point", width="0.15", fillcolor="{NAVY}"];
      new [label="Nueva", shape="ellipse"];
      review [label="En revisión", shape="ellipse"];
      confirmed [label="Confirmada", shape="ellipse"];
      false_positive [label="Falso positivo", shape="ellipse"];
      resolved [label="Resuelta", shape="ellipse"];
      deleted [label="Baja lógica\n(conserva auditoría)", shape="ellipse", fillcolor="{ORANGE}"];
      start -> new -> review;
      review -> confirmed [label="amenaza validada"];
      review -> false_positive [label="descartada"];
      confirmed -> resolved [label="tratamiento documentado"];
      false_positive -> resolved [label="cerrar"];
      new -> deleted [label="autorización"];
      review -> deleted [label="autorización"];
      resolved -> deleted [label="retención cumplida"];
    ''', "LR")
    canvas("fig17_clases", "Diagrama de clases del dominio", f'''
      Usuario [label="{{Usuario|+id: UUID\n+nombre: str\n+correo: str\n+activo: bool|+asignarRol()\n+desactivar()}}", shape="record", fillcolor="white"];
      Rol [label="{{Rol|+id: UUID\n+nombre: str\n+permisos: JSON|+autoriza()}}", shape="record", fillcolor="white"];
      Evento [label="{{EventoRed|+id: UUID\n+timestamp: datetime\n+payload: JSON|+normalizar()}}", shape="record", fillcolor="white"];
      Alerta [label="{{Alerta|+id: UUID\n+severidad: enum\n+estado: enum\n+deleted_at: datetime|+cambiarEstado()\n+bajaLogica()}}", shape="record", fillcolor="white"];
      Reporte [label="{{Reporte|+id: UUID\n+periodo: rango\n+formato: enum|+generar()\n+exportar()}}", shape="record", fillcolor="white"];
      Auditoria [label="{{Auditoria|+id: UUID\n+accion: str\n+fecha: datetime|+registrar()}}", shape="record", fillcolor="white"];
      Rol -> Usuario [label="1..*"]; Evento -> Alerta [label="0..1"];
      Usuario -> Alerta [label="gestiona"]; Usuario -> Reporte [label="genera"];
      Usuario -> Auditoria [label="registra"];
    ''', "LR")
    canvas("fig18_alto_nivel", "Arquitectura de alto nivel", f'''
      actors [label="Actores\nAdministrador · Analista", shape="rect", fillcolor="{ORANGE}"];
      web [label="Aplicación web\nPresentación + API", shape="rect"];
      domain [label="Núcleo de dominio\nUsuarios · alertas · reportes", shape="hexagon", fillcolor="{GREEN}"];
      ids [label="Adaptador IDS\nNormalización + inferencia", shape="component"];
      data [label="Adaptadores de datos\nPostgreSQL + Elasticsearch", shape="component"];
      suricata [label="Suricata", shape="component"];
      actors -> web -> domain; suricata -> ids -> domain; domain -> data;
    ''', "LR")
    canvas("fig19_bajo_nivel", "Componentes de bajo nivel", f'''
      routes [label="Rutas API\n/auth /users /alerts /reports", shape="rect"];
      controllers [label="Controladores\nValidación de entrada", shape="rect"];
      services [label="Servicios de aplicación\nCasos de uso y transacciones", shape="rect"];
      ports [label="Puertos\nRepositorios e inferencia", shape="rect"];
      adapters [label="Adaptadores\nSQL · ML · EVE JSON", shape="rect"];
      models [label="Entidades y reglas\nRBAC · estados · auditoría", shape="rect", fillcolor="{GREEN}"];
      routes -> controllers -> services -> ports -> adapters; services -> models;
    ''')
    canvas("fig20_modelo_logico", "Modelo lógico de datos y cardinalidades", f'''
      roles [label="{{roles|PK id_rol\nnombre UNIQUE\npermisos JSONB}}", shape="record", fillcolor="white"];
      users [label="{{usuarios|PK id_usuario\nFK id_rol\ncorreo UNIQUE\npassword_hash\nis_active\ndeleted_at}}", shape="record", fillcolor="white"];
      events [label="{{eventos_red|PK id_evento\ntimestamp\nsrc_ip\nfeatures JSONB\nclass\nscore}}", shape="record", fillcolor="white"];
      alerts [label="{{alertas|PK id_alerta\nFK id_evento\nFK asignado_a\nseveridad\nestado\ndeleted_at}}", shape="record", fillcolor="white"];
      reports [label="{{reportes|PK id_reporte\nFK generado_por\nperiodo\nformato\nuri}}", shape="record", fillcolor="white"];
      audit [label="{{auditoria|PK id_auditoria\nFK id_usuario\nentidad\naccion\nfecha\ndetalle JSONB}}", shape="record", fillcolor="white"];
      roles -> users [label="1 : N", arrowhead="none"]; events -> alerts [label="1 : 0..1", arrowhead="none"];
      users -> alerts [label="1 : N", arrowhead="none"]; users -> reports [label="1 : N", arrowhead="none"];
      users -> audit [label="1 : N", arrowhead="none"];
    ''', "LR")
    canvas("fig21_modelo_fisico", "Modelo físico: índices, restricciones y retención", f'''
      pg [label="PostgreSQL", shape="cylinder", fillcolor="{GREEN}"];
      constraints [label="Restricciones\nPK/FK · UNIQUE(correo)\nCHECK severidad/estado", shape="note"];
      indexes [label="Índices\nalertas(estado, fecha)\neventos(timestamp)\nauditoria(usuario, fecha)", shape="note"];
      views [label="Vistas\nalertas_activas\nreportes_resumen", shape="note"];
      retention [label="Retención\nBaja lógica + deleted_at\nRespaldo y depuración autorizada", shape="note"];
      pg -> constraints; pg -> indexes; pg -> views; pg -> retention;
    ''')
    canvas("fig22_pipeline_ml", "Pipeline de entrenamiento, evaluación e inferencia", f'''
      data [label="NSL-KDD\nEntrenamiento y prueba oficial", shape="folder"];
      clean [label="Limpieza\nDuplicados · tipos · faltantes", shape="rect"];
      split [label="Separación estratificada\nEntrenamiento / validación / prueba", shape="rect"];
      prep [label="Preprocesamiento\nOne-hot + StandardScaler", shape="rect"];
      models [label="Modelos\nRandom Forest · SVM · MLP", shape="rect"];
      metrics [label="Evaluación\nPrecisión · recall · F1 · FPR\nMatriz de confusión", shape="rect"];
      select [label="Selección documentada\nMejor F1 de ataque y latencia", shape="rect", fillcolor="{GREEN}"];
      inference [label="Inferencia en línea\nEvento → clase → alerta", shape="rect"];
      data -> clean -> split -> prep -> models -> metrics -> select -> inference;
    ''', "LR")
    print(f"Se generaron {len(list(OUT.glob('fig*.png')))} figuras en {OUT}")


if __name__ == "__main__":
    main()

