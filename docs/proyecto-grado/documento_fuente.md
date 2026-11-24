# Capítulo 1

## 1. Introducción

La transformación digital de las organizaciones ha ampliado la superficie expuesta a amenazas informáticas. Una misma institución puede recibir eventos de red, telemetría de dispositivos conectados, mensajes de correo potencialmente fraudulentos y solicitudes dirigidas a sus aplicaciones web. Cada fuente emplea formatos, niveles de riesgo y herramientas diferentes; en consecuencia, el análisis aislado dificulta establecer una visión común, conservar evidencias y priorizar acciones defensivas.

El presente proyecto de grado documenta el diseño, la implementación y la evaluación de **SIC-ML (Sistema Integrado de Ciberseguridad con Machine Learning)**, un prototipo académico que reúne cuatro capacidades: detección de intrusiones mediante Suricata y modelos de aprendizaje automático; protección de telemetría IoT con cifrado, autenticación y controles anti-repetición; análisis anti-phishing de URLs y correos `.eml`; y auditoría web defensiva de cabeceras, cookies y exposición de información. La integración se materializa en un esquema de evento común, una aplicación web y mecanismos de persistencia en Elasticsearch y PostgreSQL.

La investigación adopta un enfoque de ingeniería aplicada. Scrum organiza el trabajo en incrementos verificables, mientras que la arquitectura por capas y la arquitectura hexagonal establecen responsabilidades y límites de dependencia. El propósito no es sustituir un centro de operaciones de seguridad ni presentar un producto listo para producción, sino construir y evaluar un prototipo reproducible, trazable y técnicamente coherente dentro de un laboratorio autorizado.

El documento conserva la secuencia temática de la guía de referencia: presentación del problema, antecedentes, justificación, diseño teórico, descripción del proyecto, conclusiones, recomendaciones, bibliografía y anexos. La metodología ICONIX se sustituye por Scrum y los modelos UML se emplean como instrumentos de comunicación del diseño, no como una fase documental separada del desarrollo iterativo.

### 1.1. Presentación del Problema de Investigación

En un entorno académico de ciberseguridad es frecuente que cada práctica se resuelva con una herramienta independiente: un IDS genera registros EVE JSON, un gateway IoT imprime mensajes, un clasificador de URLs entrega una probabilidad y un escáner web produce otro informe. Aunque cada resultado puede ser correcto de manera individual, la ausencia de un contrato compartido obliga a interpretar manualmente las salidas y dificulta comparar severidades o reconstruir quién realizó una acción.

Esta fragmentación produce tres dificultades. La primera es **semántica**, porque una etiqueta de ataque, un estado de sensor y un veredicto de phishing no representan el mismo concepto ni utilizan idénticos campos. La segunda es **operativa**, puesto que las alertas y los análisis históricos quedan dispersos entre archivos, consolas y servicios. La tercera es **metodológica**, ya que una métrica elevada en un dataset no demuestra por sí sola que el sistema funcione con datos reales o que su integración sea mantenible.

SIC-ML aborda estas dificultades mediante un núcleo conceptual común: módulo de origen, tipo de evento, tipo de ataque, severidad, puntuación, fuente y contenido específico. A este núcleo se añaden identificadores de solicitud, marcas de tiempo, auditoría de acciones y almacenamiento de análisis. La solución conserva las particularidades de cada módulo en `raw` o `payload`, evitando que la normalización elimine información útil.

### 1.2. Antecedentes

#### 1.2.1. Antecedentes de la Institución

La Universidad Privada “Franz Tamayo”, Facultad de Ingeniería y Carrera de Ingeniería en Sistemas constituye el marco académico del proyecto. En este contexto, el laboratorio permite integrar programación, redes, bases de datos, inteligencia artificial y seguridad de la información en un trabajo de grado con evidencia verificable.

El proyecto se desarrolla como una iniciativa académica y no como un sistema encargado oficialmente por una unidad administrativa de la universidad. Por esta razón, no se atribuyen a la institución necesidades operativas, inversiones ni resultados de producción que no constan en el repositorio. La institución aporta el escenario formativo, la revisión docente y las condiciones para demostrar el prototipo en un entorno controlado.

#### 1.2.2. Antecedentes del Problema

Los sistemas de detección de intrusiones evolucionaron desde reglas y firmas hacia enfoques híbridos que combinan inspección de red, análisis estadístico y aprendizaje automático. Scarfone y Mell (2007) sistematizaron las funciones de los IDPS; posteriormente, Buczak y Guven (2016) describieron el uso de minería de datos y aprendizaje automático en este dominio. Sin embargo, Sommer y Paxson (2010) advirtieron que las diferencias entre los datos de entrenamiento y el tráfico real limitan la generalización de muchos modelos.

En IoT, las restricciones de procesamiento, memoria y energía exigen mecanismos de protección proporcionales al dispositivo. La literatura sobre criptografía ligera y los estándares AEAD fundamentan el uso de construcciones que protejan confidencialidad e integridad. En phishing, las características léxicas de una URL permiten clasificar enlaces sin visitar el destino, mientras que SPF, DKIM y DMARC aportan señales de autenticación del correo. Ninguna señal aislada resulta concluyente, por lo que se requiere combinar evidencias y explicar el veredicto.

![Árbol del problema: causas, problema central y efectos](figuras/fig01_arbol_problema.png)

#### 1.2.3. Antecedentes del Proyecto de Investigación

La revisión se apoya en las referencias ya reunidas en `docs/estado-del-arte.md` y en documentación técnica de las tecnologías empleadas. Se seleccionaron trabajos por su relación con IDS y aprendizaje automático, protección IoT, clasificación de phishing y seguridad web. La comparación no busca afirmar que SIC-ML supere cada investigación, sino identificar decisiones reutilizables, limitaciones y el vacío de integración que aborda el prototipo.

##### 1.2.3.1. Antecedentes Internacionales

Tabla: Antecedentes internacionales y aporte al proyecto
| Autor / institución | Año | Enfoque | Aporte a SIC-ML | Limitación reconocida |
| --- | --- | --- | --- | --- |
| Tavallaee, Bagheri, Lu y Ghorbani | 2009 | Revisión de KDD Cup 99 y NSL-KDD | Justifica un dataset inicial con menos duplicados y sesgos que KDD99 | NSL-KDD no representa todas las amenazas actuales |
| Sommer y Paxson | 2010 | Crítica al ML para detección de intrusiones | Obliga a separar validación interna, prueba oficial y despliegue real | No propone una arquitectura integrada |
| Buczak y Guven | 2016 | Revisión de minería de datos y ML en ciberseguridad | Fundamenta comparar algoritmos y métricas por clase | La heterogeneidad de escenarios impide una receta universal |
| Shone, Ngoc, Phai y Shi | 2018 | Aprendizaje profundo para IDS | Sirve de referencia para incluir un modelo neuronal junto a baselines | El coste y la interpretabilidad exigen comparación, no sustitución automática |
| Sahingoz, Buber, Demir y Diri | 2019 | Detección de phishing a partir de URLs | Respalda el uso de atributos léxicos y clasificación supervisada | Las campañas cambian y las reglas pueden ser evadidas |
| Al-Garadi et al. | 2020 | Revisión de ML y aprendizaje profundo en seguridad IoT | Relaciona restricciones de IoT, analítica y seguridad | No define el sobre criptográfico concreto del prototipo |
| OWASP Foundation | 2021 | Riesgos prioritarios en aplicaciones web | Orienta la revisión defensiva de configuración y controles | Una revisión de cabeceras no sustituye una prueba integral |

Los trabajos muestran una tendencia hacia soluciones híbridas. Para IDS resulta prudente mantener reglas de detección y comparar algoritmos; para phishing, combinar lista de dominios, modelo y heurísticas; para IoT, aplicar mecanismos explícitos de autenticación y cifrado; y para la web, delimitar el alcance de una auditoría pasiva. SIC-ML adopta estas enseñanzas sin presentar la integración como validación universal de cada técnica.

##### 1.2.3.2. Antecedentes nacionales

En la revisión documental realizada no se identificó una investigación boliviana accesible que combine los cuatro módulos de SIC-ML con el mismo contrato de eventos y la misma arquitectura. En lugar de atribuir trabajos no verificados a instituciones nacionales, se registran antecedentes **normativos e institucionales** que contextualizan la seguridad de la información en Bolivia. Estas fuentes no se consideran investigaciones equivalentes ni evidencia de resultados técnicos.

Tabla: Contexto nacional relacionado con la seguridad de la información
| Fuente | Año | Aporte al contexto | Relación con el proyecto | Diferencia de alcance |
| --- | --- | --- | --- | --- |
| Ley N.º 164, Ley General de Telecomunicaciones, Tecnologías de Información y Comunicación | 2011 | Marco para el desarrollo y uso de TIC en Bolivia | Sustenta la relevancia de proteger infraestructuras y servicios digitales | No especifica modelos ML ni una arquitectura defensiva |
| Ley N.º 223, Ley General de Firma Digital y Documento Electrónico | 2012 | Reconoce mecanismos de firma y documentos electrónicos | Refuerza la importancia de integridad, autenticidad y trazabilidad | No regula el diseño de IDS, IoT o phishing |
| AGETIC, Modelo de Seguridad y Privacidad de la Información (MOSPI) | s. f. | Lineamientos institucionales de seguridad y privacidad | Orienta la gestión responsable de información y controles | Es un marco de gestión, no un prototipo de detección |

El vacío identificado es, por tanto, de **integración experimental documentada**: disponer de un prototipo académico que una módulos defensivos heterogéneos, conserve evidencias y haga explícitas sus limitaciones. La ausencia de un antecedente idéntico no demuestra originalidad absoluta; únicamente delimita el aporte observable dentro de las fuentes revisadas.

### 1.3. Argumentación de la Importancia del Objeto de Estudio

El objeto de estudio es importante porque la seguridad no depende solamente de detectar una anomalía. También requiere representar el resultado, asignar una severidad coherente, almacenar la evidencia y facilitar su revisión. Una clasificación de red sin contexto, un correo marcado como fraudulento sin explicación o un mensaje IoT sin trazabilidad ofrecen un valor operativo limitado.

Desde la perspectiva formativa, el proyecto integra competencias que suelen estudiarse por separado. El estudiante debe analizar requisitos, construir APIs, diseñar una base de datos, aplicar controles criptográficos, entrenar y evaluar modelos, automatizar pruebas y explicar decisiones arquitectónicas. La trazabilidad entre historias de usuario, requisitos, componentes y pruebas permite evaluar no solamente el resultado visual, sino el proceso de ingeniería.

Desde la perspectiva técnica, el contrato `sicml.event.v1` reduce la fricción de integración. Un consumidor puede consultar `module`, `attack_type`, `severity`, `score` y `source` sin conocer la implementación interna del módulo. A su vez, la separación entre análisis y publicación evita que la caída temporal de Elasticsearch impida obtener un veredicto, siempre que el estado del destino quede informado.

![Alcance funcional del prototipo y relación entre módulos](figuras/fig02_alcance.png)

### 1.4. Novedad Científica

La contribución principal es una **novedad tecnológica y de integración experimental**, no la invención de un nuevo algoritmo de aprendizaje automático ni de un nuevo criptosistema. El proyecto combina un flujo de extremo a extremo que comprende adquisición controlada, análisis, normalización, persistencia, presentación y evaluación. Esta precisión evita sobredimensionar el aporte científico y permite defender resultados comprobables.

Como elementos diferenciadores se encuentran: el análisis de correos que combina autenticación declarada, URLs extraídas y señales de engaño; el esquema de evento compartido entre módulos; la combinación de almacenamiento documental para observabilidad y almacenamiento relacional para historial y alertas; y la explicitación de la distancia entre métricas de laboratorio y desempeño en producción.

La arquitectura propuesta añade valor académico al demostrar que capas y hexagonal no son alternativas excluyentes. Las capas organizan la solución por responsabilidad técnica; los puertos y adaptadores protegen el núcleo de decisiones frente a cambios de frameworks y servicios. La posibilidad de sustituir un publicador real por uno en memoria durante las pruebas es una consecuencia concreta de esta decisión.

# Capítulo 2. Justificación del Proyecto

La justificación se evalúa en relación con el alcance de un prototipo académico. No se promete una reducción económica cuantificada ni una implantación institucional inmediata. El valor reside en producir una base funcional, medible y ampliable que permita estudiar la integración de técnicas defensivas y su comportamiento bajo evidencias controladas.

## 2.1. Justificación Técnica

El proyecto es técnicamente viable porque utiliza tecnologías documentadas y disponibles: Python para análisis y aprendizaje automático, FastAPI para servicios de inferencia, Next.js y React para la interfaz y rutas de aplicación, PostgreSQL para el historial transaccional, Elasticsearch y Kibana para observabilidad, Mosquitto para mensajería MQTT y Suricata para eventos de red. Los modelos y datos de laboratorio pueden ejecutarse localmente sin depender de una plataforma comercial.

La viabilidad también deriva de la modularidad. Cada subsistema puede probarse con entradas sintéticas: un evento EVE, un sobre MQTT, una URL, un archivo `.eml` o una respuesta HTTP propia. La arquitectura por capas reduce el acoplamiento accidental y la hexagonal ofrece puntos de sustitución para pruebas. La consecuencia es un sistema susceptible de evaluación incremental, no una integración monolítica que solo pueda comprobarse al final.

Tabla: Factibilidad técnica por componente
| Componente | Recurso disponible | Evidencia de viabilidad | Condición o límite |
| --- | --- | --- | --- |
| IDS y ML | Python, scikit-learn, NSL-KDD y artefactos serializados | Pipeline, métricas y servicio `/classify` | Generalización limitada por el dataset |
| IoT seguro | ESP32, Mosquitto, `cryptography` y simulador | Firmware, gateway y benchmark de sobrecoste | Energía y latencia física requieren medición adicional |
| Anti-phishing | Random Forest, blocklist, BeautifulSoup y parser de correo | Modelo, extractor, orquestador y pruebas | Dataset sintético no equivale a campañas reales |
| Web y persistencia | Next.js, PostgreSQL, Drizzle, Elasticsearch | Rutas, esquema SQL, historial y evento común | Seguridad de producción requiere endurecimiento |

## 2.2. Justificación Económica

El prototipo reduce la barrera económica de experimentación al aprovechar software de código abierto y datasets académicos. La mayor parte del procesamiento puede ejecutarse en un equipo de desarrollo; el hardware IoT se limita a nodos ESP32, sensores básicos y un gateway que puede ser una computadora existente. Esta configuración permite estudiar los conceptos sin contratar infraestructura en la nube.

No se calcula un retorno de inversión porque no existe una línea base operativa ni datos de costes evitados. En su lugar, el capítulo de implementación presenta una estimación referencial de recursos y distingue hardware, software, tiempo de desarrollo y trabajo de evaluación. Esta forma de justificación es más verificable que atribuir ahorros hipotéticos a la detección automatizada.

## 2.3. Justificación Social

La formación en ciberseguridad defensiva contribuye a desarrollar capacidades para proteger servicios digitales y datos personales. El proyecto promueve una comprensión crítica de la inteligencia artificial: una puntuación no es una sentencia, un modelo puede fallar ante nuevos datos y toda alerta debe conservar contexto para su revisión. Este enfoque reduce el riesgo de automatizar decisiones sin supervisión.

El repositorio evita procedimientos ofensivos contra terceros y limita las pruebas a recursos propios, datasets públicos y tráfico sintético. Así, el aprendizaje se realiza sin exponer sistemas ajenos. La documentación de riesgos, sesgos y límites también tiene valor social porque favorece un uso responsable de la tecnología.

## 2.4. Justificación Legal y Ética

El tratamiento de correos, direcciones IP y telemetría exige minimizar datos y restringir el acceso. Durante el laboratorio se emplean muestras sintéticas o propias; antes de cualquier piloto con información real deberán definirse finalidad, base de legitimación, tiempo de retención, anonimización y responsables. La base de datos incorpora borrado lógico y auditoría, pero estos mecanismos no sustituyen una política institucional de privacidad.

La Constitución Política del Estado boliviano reconoce la intimidad y la protección de datos personales; las leyes 164 y 223 ofrecen contexto para las TIC y los documentos electrónicos. Su mención no constituye una certificación de cumplimiento. La evaluación legal de una implantación real requeriría revisar las normas aplicables, contratos, políticas internas y el tratamiento concreto de cada dato.

Desde la ética profesional, el sistema se limita a defensa y análisis autorizado. La auditoría web no envía cargas de inyección, las evidencias IoT se capturan en el gateway propio y los informes deben distinguir hechos, estimaciones y recomendaciones. Estas restricciones son requisitos del proyecto, no advertencias accesorias.

# Capítulo 3. Diseño Teórico de la Investigación

El diseño teórico delimita el problema, el alcance y los objetivos que orientan el desarrollo. Se adopta un enfoque aplicado, cuantitativo en la evaluación de métricas y cualitativo en el análisis arquitectónico. La unidad de análisis es el prototipo SIC-ML y las unidades de observación son los eventos de red, mensajes IoT, URLs, correos de muestra, respuestas HTTP y registros de auditoría generados en el laboratorio.

## 3.1. Problemática

Las herramientas de seguridad producen información valiosa, pero su diversidad dificulta utilizarla de forma coordinada. En el escenario de partida, cada módulo puede tener su propio formato de salida y criterio de riesgo. La integración tardía suele resolverse con transformaciones puntuales que dispersan la lógica entre rutas, scripts y componentes visuales, aumentando el coste de mantenimiento.

A esta dificultad se suma la evaluación incompleta de los modelos. Un valor F1 cercano a uno en una partición interna puede coexistir con un rendimiento inferior en una prueba oficial o en tráfico actual. Si el sistema solo muestra la cifra más favorable, el usuario puede obtener una confianza no justificada. El problema de investigación incluye, por tanto, tanto la arquitectura de integración como la comunicación responsable de la evidencia.

Tabla: Causas y efectos de la fragmentación
| Causa | Manifestación en el escenario | Efecto | Respuesta de ingeniería |
| --- | --- | --- | --- |
| Formatos heterogéneos | EVE JSON, MQTT, URL/.eml y resultados HTTP | Comparación manual y duplicación de transformaciones | Esquema `sicml.event.v1` y adaptadores |
| Reglas distribuidas | Scores y severidades calculados en distintos scripts | Decisiones difíciles de explicar | Políticas explícitas y resumen de motivos |
| Persistencia desigual | Consolas, archivos y bases sin relación común | Pérdida de historial y trazabilidad | PostgreSQL para historial y Elasticsearch para eventos |
| Evaluación parcial | Una sola partición o dataset sintético | Sobreestimación de capacidad predictiva | Prueba oficial, límites y evidencias reproducibles |

## 3.2. Formulación del Problema

**Problema general.** ¿Cómo diseñar y evaluar un prototipo integrado de ciberseguridad que unifique la detección de intrusiones, la protección de telemetría IoT, el análisis anti-phishing y la auditoría web defensiva, manteniendo trazabilidad, modularidad y una interpretación responsable de los resultados?

Tabla: Preguntas específicas de investigación
| Código | Pregunta | Evidencia requerida para responderla |
| --- | --- | --- |
| PE-01 | ¿Qué requisitos y límites arquitectónicos permiten integrar los cuatro módulos sin acoplar el dominio a los frameworks? | Matriz de requisitos, vistas por capas y puertos/adaptadores |
| PE-02 | ¿Qué desempeño presentan los modelos IDS en validación interna y en el archivo oficial KDDTest+? | Accuracy, precisión, recall, F1 y matrices de confusión |
| PE-03 | ¿Cómo proteger la telemetría IoT frente a lectura, modificación y repetición en el laboratorio? | AES-CCM, HMAC, nonce, control de frecuencia y casos de rechazo |
| PE-04 | ¿Cómo consolidar señales de autenticación y contenido de un correo en un veredicto explicable? | Reglas de score, análisis de muestras y pruebas de API |
| PE-05 | ¿Cómo verificar la integración sin ocultar fallos de servicios externos? | Contratos, timeouts, logging, pruebas unitarias e integración controlada |

## 3.3. Delimitación de Contenido

El contenido comprende la clasificación binaria de eventos de red como `normal` o `attack`; la protección y validación de mensajes de sensores; la puntuación de URLs y análisis de correos `.eml`; la revisión pasiva de configuración web; y la presentación de eventos, alertas, análisis e informes. El desarrollo se apoya en datos sintéticos, NSL-KDD y recursos del propio laboratorio.

Tabla: Alcance incluido y excluido
| Dentro del alcance | Fuera del alcance |
| --- | --- |
| Prototipo local de IDS con Suricata, Filebeat, Elasticsearch y ML | Protección garantizada de una red de producción |
| Clasificación de URLs y análisis defensivo de archivos `.eml` | Navegación automática a enlaces sospechosos o bloqueo de correos reales |
| Cifrado y autenticación de telemetría en nodos/simulador | Certificación criptográfica o evaluación formal de hardware |
| Revisión de cabeceras, cookies y exposición en sitios propios | Explotación de vulnerabilidades, escaneo de terceros o pruebas de intrusión |
| Dashboard, historial, auditoría y eventos normalizados | SOC comercial, respuesta automatizada y disponibilidad de misión crítica |
| Evaluación con métricas y pruebas reproducibles | Afirmar precisión universal o ausencia de falsos positivos |

## 3.4. Delimitación Temporal

La planificación de referencia se estructura en doce semanas y seis sprints de dos semanas. Esta calendarización organiza el trabajo documentado en el roadmap; no se presenta como un registro diario de actividades ni como una medición de velocidad real. Los incrementos se ordenan desde la infraestructura común hasta la integración y la defensa del proyecto.

## 3.5. Delimitación Espacial

El desarrollo y las demostraciones se circunscriben al entorno académico de La Paz, Bolivia, y a un laboratorio local compuesto por una estación de trabajo, servicios en contenedores o procesos locales y, cuando esté disponible, hardware ESP32 conectado a una red Wi-Fi propia. Elasticsearch, Kibana, PostgreSQL, Mosquitto y los servicios FastAPI se ejecutan en puertos locales configurables.

No se analizan redes públicas ni dispositivos de terceros. Las capturas de tráfico se limitan al gateway del laboratorio y los sitios web objetivo deben ser propios o estar expresamente autorizados. Esta delimitación espacial también define la validez de los resultados: las cifras obtenidas no se trasladan automáticamente a otra infraestructura.

## 3.6. Objetivos

### 3.6.1. Objetivo General

Diseñar, implementar y evaluar un prototipo integrado de ciberseguridad con aprendizaje automático que unifique la detección de intrusiones, la protección de telemetría IoT, el análisis anti-phishing y la auditoría web defensiva mediante eventos normalizados, una aplicación web y una arquitectura por capas con puertos y adaptadores, empleando Scrum para la entrega incremental de funcionalidades verificables en un laboratorio autorizado.

### 3.6.2. Objetivos Específicos

- **OE1.** Analizar los requisitos funcionales y no funcionales del sistema, estableciendo actores, historias de usuario, criterios de aceptación, reglas de dependencia y una trazabilidad verificable entre problema, diseño, componentes y pruebas.
- **OE2.** Implementar y evaluar un pipeline IDS que compare Random Forest, SVM lineal y una red neuronal MLP sobre NSL-KDD, diferenciando la selección por validación interna de la evaluación con el archivo oficial KDDTest+.
- **OE3.** Proteger la telemetría IoT mediante AES-128-CCM, HMAC-SHA256, nonce y límites de frecuencia, documentando los estados de aceptación o rechazo y el sobrecoste observado en el simulador.
- **OE4.** Desarrollar el análisis anti-phishing de URLs y correos `.eml`, integrando blocklist, modelo, reglas, autenticación de cabeceras, extracción de enlaces, score global, veredicto individual y resumen ejecutivo.
- **OE5.** Integrar los resultados en un contrato `sicml.event.v1`, una aplicación web con control de roles, persistencia en PostgreSQL y publicación en Elasticsearch, conservando evidencia de errores y degradación de servicios.
- **OE6.** Verificar la calidad del prototipo mediante pruebas unitarias, de API, integración y revisión estática, y documentar métricas, limitaciones, reproducibilidad y recomendaciones para trabajos futuros.

![Cadena de consistencia entre problema, objetivo y resultado](figuras/fig03_matriz_consistencia.png)

## 3.7. Matriz de Consistencia

Tabla: Matriz de consistencia entre objetivos, variables e indicadores
| Objetivo | Variable o dimensión | Indicador | Instrumento / fuente |
| --- | --- | --- | --- |
| OE1 | Coherencia y trazabilidad del diseño | Requisitos con historia, componente y prueba asociados | Matrices de requisitos y trazabilidad |
| OE2 | Desempeño predictivo IDS | F1 de ataque, precisión, recall y accuracy por conjunto | `ids/ml/artifacts/*.json` |
| OE3 | Protección y coste de telemetría | Estados válidos/inválidos; bytes y tiempo del simulador | Gateway y `iot/benchmarks/overhead.json` |
| OE4 | Calidad del análisis anti-phishing | F1 de laboratorio, veredictos de muestras y errores HTTP controlados | Modelo, pruebas y correos `.eml` |
| OE5 | Interoperabilidad y trazabilidad | Eventos con campos requeridos, análisis persistidos y auditoría | JSON Schema, SQL y rutas API |
| OE6 | Verificabilidad del software | Pruebas superadas, errores detectados y cobertura de escenarios | pytest, TypeScript, ESLint y evidencias |

El supuesto de trabajo sostiene que una integración basada en contratos y puertos mejora la trazabilidad y la capacidad de prueba frente a salidas aisladas. No se formula una hipótesis causal sobre reducción de incidentes o tiempos de respuesta, porque el proyecto no dispone de una medición longitudinal en producción. La aceptación se basa en indicadores observables dentro del prototipo.

# Capítulo 4. Metodología de Desarrollo con Scrum

Scrum se adopta como marco de trabajo para gestionar un problema amplio mediante incrementos pequeños y demostrables. Su propósito no es eliminar el análisis ni el diseño, sino realizarlos de manera continua y con retroalimentación. Cada sprint combina revisión de requisitos, modelado, implementación, pruebas y documentación; de este modo, los diagramas UML se mantienen vinculados a una funcionalidad concreta.

La planificación que sigue es una reconstrucción coherente del roadmap y del alcance final del repositorio. No se inventan actas de reuniones, velocidades medidas ni aceptaciones que no consten. Los puntos de historia representan esfuerzo relativo para planificar y no equivalen a horas ni a una medición de productividad individual.

## 4.1. Selección del Enfoque Metodológico

Tabla: Comparación de enfoques considerados
| Criterio | Cascada | ICONIX | Scrum | Decisión para SIC-ML |
| --- | --- | --- | --- | --- |
| Incertidumbre técnica | Requisitos tempranos rígidos | Modelado guiado por casos de uso | Aprendizaje por incrementos | Scrum facilita revisar datasets, APIs y hardware |
| Entrega de valor | Principalmente al final | Diseño y luego implementación | Incremento en cada sprint | Se requieren demostraciones frecuentes |
| Documentación | Extensa y temprana | UML ligero pero central | La necesaria para el incremento | Se conservan diagramas útiles y trazabilidad |
| Gestión del cambio | Costosa al final | Moderada | Backlog reordenado por valor y riesgo | Adecuada para investigación aplicada |

La elección no implica que Scrum sustituya al método de investigación. El diseño teórico define preguntas, variables e indicadores; Scrum organiza la construcción del artefacto con el que se obtiene la evidencia. Ambos planos se relacionan mediante la matriz de consistencia y los criterios de aceptación.

## 4.2. Elementos del Marco de Trabajo

![Ciclo de trabajo Scrum aplicado a SIC-ML](figuras/fig04_scrum_ciclo.png)

El Product Goal consiste en disponer de un prototipo integrado que demuestre capacidades defensivas con eventos normalizados y evidencias reproducibles. Cada sprint posee un objetivo acotado, un Sprint Backlog y un incremento. La revisión se centra en el resultado observable y la retrospectiva identifica mejoras de proceso para el siguiente ciclo.

![Roles, eventos y artefactos de Scrum](figuras/fig05_scrum_roles.png)

Tabla: Asignación académica de responsabilidades
| Responsabilidad | Asignación en el proyecto | Evidencia esperada |
| --- | --- | --- |
| Product Owner | Visión y prioridades acordadas con la dirección académica; el estudiante mantiene el backlog | Alcance priorizado y decisiones de aceptación |
| Scrum Master | El estudiante facilita su propio proceso y retira impedimentos con apoyo del docente | Impedimentos y acciones de mejora registrados |
| Equipo de desarrollo | El estudiante asume análisis, diseño, implementación, pruebas y documentación | Código, diagramas, pruebas y memoria |
| Interesados | Docente, revisores y usuarios de demostración con roles admin/analista/viewer | Observaciones de revisión y validación del prototipo |

Al tratarse de un proyecto individual, los roles describen responsabilidades lógicas y no afirman la existencia de un equipo Scrum completo. Esta adaptación es una limitación del contexto académico: no se simulan daily meetings entre varias personas ni una división artificial de programadores.

## 4.3. Eventos y Compromisos

Tabla: Eventos Scrum y aplicación al proyecto
| Evento | Aplicación | Resultado verificable |
| --- | --- | --- |
| Sprint | Ventana fija de dos semanas | Objetivo y alcance del incremento |
| Sprint Planning | Selección de historias por valor, dependencia y riesgo | Sprint Backlog con criterios de aceptación |
| Daily Scrum | Autorrevisión breve del avance, plan e impedimentos | Notas de bloqueo y próximos pasos |
| Sprint Review | Demostración del incremento al docente o interesado | Evidencia funcional y retroalimentación |
| Retrospective | Revisión de calidad, estimación y organización | Una o dos mejoras concretas para el siguiente sprint |

La Definition of Ready es una práctica complementaria, no un artefacto obligatorio de Scrum. Una historia se considera preparada cuando tiene actor, necesidad, criterios de aceptación, datos de prueba y dependencias identificadas. La Definition of Done exige código versionado, pruebas pertinentes, documentación actualizada y demostración en menos de diez minutos, de acuerdo con `docs/definition-of-done.md`.

## 4.4. Plan de Sprints e Incrementos

![Plan de referencia de seis sprints de dos semanas](figuras/fig06_plan_sprints.png)

Tabla: Objetivos y entregables de los sprints
| Sprint | Semanas | Sprint Goal | Incremento demostrable |
| --- | --- | --- | --- |
| S1 | 1–2 | Establecer la base y la visibilidad común | Repositorio, esquema de evento, PostgreSQL y pipeline ELK de muestra |
| S2 | 3–4 | Construir el pipeline experimental IDS | Preprocesamiento, entrenamiento, comparación y métricas oficiales |
| S3 | 5–6 | Exponer inferencia y primeros análisis | FastAPI IDS, puntuación de URLs, artefactos versionados y pantalla de modelos |
| S4 | 7–8 | Proteger telemetría IoT | Nodo/simulador, gateway, anti-replay, límites y benchmark |
| S5 | 9–10 | Integrar análisis anti-phishing y auditoría defensiva | URL, `.eml`, eventos, alertas, pruebas y escáner pasivo |
| S6 | 11–12 | Validar el sistema integrado y cerrar la memoria | Pruebas E2E, documentación, diagramas, conclusiones y defensa |

La secuencia prioriza primero los riesgos de integración y evaluación. El hardware y las campañas reales no son condiciones para avanzar: existen simuladores y muestras controladas. Sin embargo, cualquier evidencia obtenida por simulación se etiqueta como tal y no se presenta como medición física.

## 4.5. Gestión de Riesgos

![Matriz inicial de probabilidad e impacto de los riesgos](figuras/fig42_riesgos.png)

Tabla: Registro y tratamiento de riesgos iniciales
| ID | Riesgo | P×I | Respuesta planificada | Indicador de control |
| --- | --- | --- | --- | --- |
| R1 | Dataset poco representativo del tráfico actual | 4×5=20 | Separar prueba oficial, documentar límites y proponer datos modernos | Diferencia de F1 entre conjuntos visible |
| R2 | Alcance excesivo para el tiempo disponible | 4×4=16 | Priorizar flujos verticales y diferir extensiones | Incremento demostrable por sprint |
| R3 | Hardware no disponible o incompatible | 3×3=9 | Usar simulador y dejar mediciones físicas como pendiente | Origen de cada medición identificado |
| R4 | Falsos positivos que induzcan decisiones erróneas | 4×3=12 | Mostrar score, motivos y revisión humana | Veredicto acompañado de evidencia |
| R5 | Caída de Elasticsearch o PostgreSQL | 3×4=12 | Timeouts, mejor esfuerzo y estado por destino | Respuesta informa error sin ocultarlo |
| R6 | Exposición de claves o datos sensibles | 2×5=10 | Variables de entorno, secretos fuera del documento y muestras sintéticas | Revisión de configuración y logs |

Los riesgos se revisan al planificar y al cerrar cada sprint. La matriz muestra la valoración inicial; no constituye una medición estadística de frecuencia. Las acciones de mitigación reducen exposición, pero no eliminan la necesidad de evaluar el prototipo antes de cualquier uso real.

# Capítulo 5. Descripción del Proyecto

Este capítulo traduce los objetivos en requisitos, historias, casos de uso y decisiones de diseño. La estructura conserva los apartados de la guía, pero los integra en el trabajo iterativo de Scrum. Los artefactos se derivan del repositorio y se revisan contra su comportamiento: los nombres de rutas, tablas, modelos, umbrales y puertos corresponden al código analizado.

> **Criterio de honestidad técnica.** “Implementado” significa que existe código o evidencia en el repositorio; no implica certificación para producción. “Parcial” indica que falta una validación o un adaptador. “Propuesto” identifica una mejora arquitectónica todavía no incorporada. Esta distinción es especialmente importante en la arquitectura hexagonal, cuyo diseño objetivo se describe sin ocultar el acoplamiento actual de algunos módulos.

## 5.1. Revisión y Análisis de Requisitos con Scrum

La revisión de requisitos se realiza sobre el Product Backlog y al inicio de cada sprint. El equipo verifica que cada historia tenga un actor identificable, un beneficio, datos de prueba y criterios observables. Las conversaciones con el docente y las demostraciones sirven para ajustar el alcance; el repositorio y las evidencias permiten comprobar que el criterio acordado se transformó en una capacidad real.

### 5.1.1. Técnicas de Levantamiento

Tabla: Técnicas de levantamiento de requisitos
| Técnica | Aplicación en SIC-ML | Resultado |
| --- | --- | --- |
| Análisis documental | Revisión de guías OWASP, RFC, NIST y estado del arte | Restricciones de seguridad y criterios de evaluación |
| Observación del flujo actual | Seguimiento de EVE, MQTT, `.eml`, respuestas HTTP y logs | Contratos de entrada, salida y errores |
| Prototipado | Paneles, formularios y respuestas JSON | Validación temprana de navegación y presentación |
| Historias de usuario | Necesidades expresadas por rol y beneficio | Backlog priorizado y criterios de aceptación |
| Revisión de incremento | Demostraciones de APIs, modelos y dashboard | Retroalimentación y refinamiento del backlog |

### 5.1.2. Interesados y Necesidades

Tabla: Interesados del sistema
| Interesado | Necesidad principal | Interacción con el sistema |
| --- | --- | --- |
| Administrador | Gobernar usuarios, roles, registros y configuración | Gestión de equipo, auditoría, restauración y borrado físico |
| Analista | Investigar eventos y conservar evidencias | Analiza URLs/correos, consulta alertas, dispositivos y modelos |
| Visualizador | Consultar información sin alterar datos | Lectura de dashboard, alertas, dispositivos, phishing y modelos |
| Nodo IoT | Enviar telemetría íntegra y confidencial | Publica sobres protegidos en MQTT |
| Gateway | Validar mensajes y generar eventos | HMAC, nonce, frecuencia, descifrado y publicación |
| Servicio IDS | Clasificar eventos y exponer estado del modelo | Recibe EVE/features y publica resultados |
| Servicio anti-phishing | Puntuar URL/correo y explicar el veredicto | Extrae señales, consolida score y publica eventos |
| Docente o revisor | Evaluar funcionamiento y trazabilidad | Revisa incrementos, métricas, pruebas y documentación |

## 5.2. Especificación de Requisitos

### 5.2.1. Actores y Permisos

Tabla: Actores y autorización funcional
| Actor | Lectura | Escritura/análisis | Administración | Restricciones |
| --- | --- | --- | --- | --- |
| Administrador | Todos los módulos | Todas las acciones de analista | Usuarios, auditoría y ajustes | Borrado físico con confirmación |
| Analista | Módulos operativos | Escaneos, análisis y altas/bajas lógicas | Sin gestión de usuarios | No realiza borrado físico |
| Visualizador | Paneles e historiales permitidos | No | No | Acceso de solo lectura |
| Servicio de análisis | Artefactos y configuración propia | Publica resultados según contrato | No administra perfiles | No suplanta autorización del usuario |
| Nodo/gateway IoT | Claves y configuración local | Publica/valida telemetría | No accede al panel web | Opera en red de laboratorio |

### 5.2.2. Tabla de Requerimientos Funcionales

Tabla: Requisitos funcionales RF-01 a RF-12
| ID | Requisito | Criterio de aceptación resumido | Prioridad | Estado |
| --- | --- | --- | --- | --- |
| RF-01 | Autenticar y cerrar sesión | Credenciales válidas crean sesión; logout la elimina | Must | Implementado |
| RF-02 | Autorizar por rol | Viewer no escribe; admin/analista escriben; hard delete solo admin | Must | Implementado |
| RF-03 | Presentar dashboard | Muestra información operativa procedente de persistencia | Must | Implementado |
| RF-04 | Consultar alertas y dispositivos | Lista registros activos con severidad/estado y fecha | Must | Implementado |
| RF-05 | Clasificar eventos de red | `/classify` devuelve etiqueta, score, severidad y latencia | Must | Implementado |
| RF-06 | Consultar estado y métricas de modelos | `/health/models` distingue artefacto, métricas y modelo activo | Must | Implementado |
| RF-07 | Entrenar y evaluar modelos IDS | Genera artefactos y separa validación interna de KDDTest+ | Must | Implementado |
| RF-08 | Analizar una URL | Devuelve fuente, scores, features, notas y veredicto | Must | Implementado |
| RF-09 | Mantener lista de dominios de phishing | Permite refrescar y consultar coincidencias de dominio | Should | Implementado |
| RF-10 | Extraer URLs de correo | Procesa plain/HTML, desofusca, normaliza, deduplica y conserva metadatos | Must | Implementado |
| RF-11 | Analizar cabeceras de correo | Resume SPF/DKIM/DMARC y coherencia de dominios | Must | Implementado |
| RF-12 | Consolidar análisis de correo | Devuelve score global, veredicto, URLs y resumen ejecutivo | Must | Implementado |

Tabla: Requisitos funcionales RF-13 a RF-24
| ID | Requisito | Criterio de aceptación resumido | Prioridad | Estado |
| --- | --- | --- | --- | --- |
| RF-13 | Aceptar `.eml` por API | Admite multipart o base64 y valida tamaño/tipo/contenido | Must | Implementado |
| RF-14 | Generar evento para correo de riesgo | suspicious/phish produce `phish_email` y severidad por score | Must | Implementado |
| RF-15 | Publicar en Elasticsearch y PostgreSQL | Informa estado por destino sin ocultar errores | Must | Implementado |
| RF-16 | Crear alerta desde la web | Automática si score alto o manual idempotente | Must | Implementado |
| RF-17 | Proteger telemetría IoT | AES-CCM y HMAC; payload ilegible sin clave | Must | Implementado |
| RF-18 | Rechazar replay y frecuencia excesiva | Registra `replay`, `rate_limited`, `invalid_hmac` o `decrypt_fail` | Must | Implementado |
| RF-19 | Normalizar eventos de módulos | Evento contiene schema, módulo, tipo, ataque y severidad | Must | Implementado |
| RF-20 | Auditar configuración web | Revisa cabeceras, cookies y exposición sin payloads | Must | Implementado |
| RF-21 | Persistir historial y auditoría | Guarda análisis en `scans` y acciones en `audit_logs` | Must | Implementado |
| RF-22 | Gestionar borrado y restauración | Borrado lógico, restauración y borrado físico restringido | Should | Implementado |
| RF-23 | Generar informes | Presenta informes y contenido exportable según filtros | Should | Implementado |
| RF-24 | Comprobar salud de dependencias | Expone estados de base, IDS, phishing y modelos | Should | Implementado |

### 5.2.3. Requisitos No Funcionales

Tabla: Requisitos no funcionales y criterios medibles
| ID | Atributo | Criterio de aceptación | Verificación / alcance |
| --- | --- | --- | --- |
| RNF-01 | Rendimiento IDS | Inferencia menor que 5 s; el servicio incluye `within_5s` | Campo y tiempo local por solicitud |
| RNF-02 | Tiempo de análisis de correo | Timeout configurable de 20 s; exceso devuelve 504 | Prueba automatizada de timeout |
| RNF-03 | Límite de entrada | `.eml` máximo 10 MB y hasta 300 URLs extraídas | Pruebas 413 y tope defensivo |
| RNF-04 | Seguridad de acceso | Sesión, RBAC, verificación de rol en servidor y secretos por entorno | Rutas y funciones de autorización |
| RNF-05 | Interoperabilidad | JSON Schema común y APIs con respuestas estructuradas | Validación de campos y contratos |
| RNF-06 | Observabilidad | Log JSON con request_id, duración, veredicto y destino | Revisión de salida del servicio |
| RNF-07 | Resiliencia | Fallo de publicación no borra el resultado del análisis | Estado `event.elasticsearch/postgres` |
| RNF-08 | Mantenibilidad | Dependencias hacia el núcleo y módulos separados por responsabilidad | Revisión de paquetes y puertos |
| RNF-09 | Portabilidad | Servicios locales y configuración mediante variables | Guías de arranque y entornos |
| RNF-10 | Reproducibilidad | Datos, artefactos, métricas y comandos identificados | README, JSON y scripts |
| RNF-11 | Usabilidad | Veredicto destacado, autenticación legible, tabla de URLs y errores claros | Panel y recorrido de casos de uso |
| RNF-12 | Privacidad | Muestras controladas, minimización y acceso restringido | Revisión de alcance y datos |
| RNF-13 | Auditabilidad | Acciones relevantes conservan actor, entidad, fecha y detalles | Tabla `audit_logs` |
| RNF-14 | Compatibilidad | Python 3.10+, Next.js 15 y PostgreSQL local; fallback MLP si no hay TensorFlow | requirements y manifiesto |
| RNF-15 | Explicabilidad | Scores acompañados de fuente, motivos, features o autenticación | Respuestas URL/correo y UI |

### 5.2.4. Historias de Usuario y Product Backlog

Las historias se priorizan con MoSCoW y se estiman en puntos relativos. La asignación a sprint indica el momento de entrega planificado dentro de la secuencia de referencia. El total del backlog resumido es de 94 puntos; esta cifra sirve para comprobar la capacidad del plan, no para afirmar una velocidad real.

Tabla: Product Backlog priorizado
| HU | Historia resumida | RF relacionados | Puntos | Sprint | Prioridad |
| --- | --- | --- | --- | --- | --- |
| HU-01 | Como usuario, quiero iniciar sesión para acceder según mi rol | RF-01/02 | 5 | S1 | Must |
| HU-02 | Como analista, quiero un dashboard para consultar el estado general | RF-03/04 | 5 | S1 | Must |
| HU-03 | Como sistema, quiero normalizar eventos para compartir un contrato | RF-19 | 5 | S1 | Must |
| HU-04 | Como analista, quiero entrenar modelos IDS para comparar evidencias | RF-07 | 8 | S2 | Must |
| HU-05 | Como analista, quiero clasificar flujos para identificar ataques | RF-05 | 5 | S3 | Must |
| HU-06 | Como analista, quiero consultar el modelo activo y sus métricas | RF-06 | 3 | S3 | Must |
| HU-07 | Como nodo, quiero cifrar y firmar telemetría para protegerla | RF-17 | 8 | S4 | Must |
| HU-08 | Como gateway, quiero rechazar replay y flooding para reducir abuso | RF-18 | 5 | S4 | Must |
| HU-09 | Como analista, quiero puntuar URLs para reconocer phishing | RF-08/09 | 8 | S3 | Must |
| HU-10 | Como analista, quiero estudiar cabeceras para detectar suplantación | RF-11 | 3 | S5 | Must |
| HU-11 | Como analista, quiero extraer enlaces de un correo para evaluarlos | RF-10 | 5 | S5 | Must |
| HU-12 | Como analista, quiero un veredicto global del correo para priorizar | RF-12/13 | 5 | S5 | Must |
| HU-13 | Como analista, quiero crear alertas para dar seguimiento al riesgo | RF-14/15/16 | 5 | S5 | Must |
| HU-14 | Como auditor, quiero revisar configuración web sin explotarla | RF-20 | 3 | S5 | Should |
| HU-15 | Como administrador, quiero gestionar usuarios para controlar acceso | RF-02/21 | 5 | S1 | Must |
| HU-16 | Como usuario, quiero historial e informes para conservar evidencia | RF-21/23 | 5 | S6 | Should |
| HU-17 | Como administrador, quiero borrado/restauración para gestionar registros | RF-22 | 3 | S6 | Should |
| HU-18 | Como revisor, quiero pruebas y logs para verificar el sistema | RF-24 y RNF | 8 | S6 | Must |

### 5.2.5. Tarjetas de Historias y Criterios de Aceptación

Tabla: HU-01 · Autenticación y autorización
| Campo | Especificación |
| --- | --- |
| Historia | Como usuario registrado quiero iniciar sesión para acceder únicamente a las funciones permitidas por mi rol. |
| Prioridad / riesgo | Alta / alto: de ella dependen el historial y las acciones administrativas. |
| Criterio 1 | Dadas credenciales válidas, cuando envío el formulario, entonces se crea la sesión y accedo al panel. |
| Criterio 2 | Dada una sesión viewer, cuando intento analizar o administrar, entonces la acción se deniega en servidor. |
| Criterio 3 | Al cerrar sesión, la cookie deja de utilizarse para nuevas operaciones protegidas. |
| Trazabilidad | RF-01/02 · CU-01 · pruebas de autenticación y RBAC · Sprint S1 |

Tabla: HU-04 · Entrenamiento y evaluación IDS
| Campo | Especificación |
| --- | --- |
| Historia | Como analista quiero comparar varios algoritmos para seleccionar un modelo con evidencia y no solo por accuracy. |
| Prioridad / riesgo | Alta / alto: la antigüedad del dataset puede inducir conclusiones incorrectas. |
| Criterio 1 | El pipeline limpia, codifica, escala y divide KDDTrain+ de forma estratificada 70/15/15. |
| Criterio 2 | La selección utiliza F1 de ataque en validación; KDDTest+ permanece reservado para evaluación. |
| Criterio 3 | Se guardan modelo, scaler, encoder, features, manifiesto, métricas y matriz de confusión. |
| Trazabilidad | RF-07 · CU-02 · OE2 · métricas IDS · Sprint S2 |

Tabla: HU-07 · Telemetría IoT protegida
| Campo | Especificación |
| --- | --- |
| Historia | Como responsable del laboratorio quiero que los nodos cifren y firmen la telemetría para impedir lectura o modificación no autorizada. |
| Prioridad / riesgo | Alta / alto: claves de laboratorio deben sustituirse antes de cualquier despliegue. |
| Criterio 1 | El nodo genera un nonce y cifra el JSON con AES-128-CCM y tag de 16 bytes. |
| Criterio 2 | El sobre incluye HMAC-SHA256 sobre el blob cifrado, identificador y nonce. |
| Criterio 3 | Un HMAC o tag inválido no produce telemetría aceptada y queda registrado. |
| Trazabilidad | RF-17 · CU-03 · OE3 · simulador/gateway · Sprint S4 |

Tabla: HU-08 · Detección de replay y frecuencia
| Campo | Especificación |
| --- | --- |
| Historia | Como gateway quiero rechazar nonces repetidos y exceso de frecuencia para reducir abusos del canal. |
| Criterio 1 | Un nonce ya visto para el mismo nodo genera estado `replay`. |
| Criterio 2 | Más de 2 mensajes por segundo en la ventana de 10 s genera `rate_limited`. |
| Criterio 3 | El evento conserva nodo, nonce y estado, incluso si Elasticsearch no está disponible. |
| Trazabilidad | RF-18 · CU-03 · pruebas de gateway · Sprint S4 |

Tabla: HU-11 · Extracción de URLs de correo
| Campo | Especificación |
| --- | --- |
| Historia | Como analista quiero obtener enlaces normalizados del cuerpo del correo para evaluarlos sin visitar sus destinos. |
| Criterio 1 | Se procesan partes plain y HTML no adjuntas, decodificando quoted-printable y base64. |
| Criterio 2 | Se reconocen href/src y otros atributos, entidades HTML y ofuscaciones hxxp, `[.]` y variantes. |
| Criterio 3 | La salida deduplica e incluye origen, atributo, texto visible, mismatch y ocurrencias. |
| Trazabilidad | RF-10 · CU-04 · pruebas de `extract_urls` · Sprint S5 |

Tabla: HU-12 · Veredicto global de correo
| Campo | Especificación |
| --- | --- |
| Historia | Como analista quiero un veredicto global explicable para priorizar correos sospechosos o fraudulentos. |
| Criterio 1 | Cada URL recibe score y veredicto propio; el score global combina URL máxima y riesgo de autenticación. |
| Criterio 2 | Se devuelve clean, suspicious o phish con umbrales 0,4 y 0,7 y un resumen de motivos. |
| Criterio 3 | Un archivo inválido o excesivo devuelve un error comprensible y request_id. |
| Trazabilidad | RF-12/13 · CU-04 · pruebas de orquestador/API · Sprint S5 |

Tabla: HU-13 · Evento y alerta de correo
| Campo | Especificación |
| --- | --- |
| Historia | Como analista quiero convertir un correo de riesgo en evento y alerta para conservar su seguimiento. |
| Criterio 1 | Un correo clean no genera evento; suspicious/phish sí construye `phish_email`. |
| Criterio 2 | La publicación informa por separado Elasticsearch y PostgreSQL, sin invalidar el análisis. |
| Criterio 3 | La web guarda historial y permite crear alerta manual de forma idempotente o automática si score ≥ 0,75. |
| Trazabilidad | RF-14/15/16/21 · CU-05 · pruebas de evento/API · Sprint S5 |

Tabla: HU-18 · Verificación y evidencia
| Campo | Especificación |
| --- | --- |
| Historia | Como revisor quiero ejecutar pruebas y consultar logs para comprobar el comportamiento del incremento. |
| Criterio 1 | Las pruebas no publican en servicios reales y cubren entradas válidas, inválidas, límites y timeout. |
| Criterio 2 | La aplicación web supera TypeScript y ESLint sin errores en los archivos analizados. |
| Criterio 3 | El servicio registra request_id, estado, duración, veredicto, score y resultado de destinos. |
| Trazabilidad | RNF-01/02/03/06/07 · OE6 · evidencias del capítulo 5.8 · Sprint S6 |

## 5.3. Análisis y Diseño del Sistema

El análisis se concreta en diagramas de casos de uso y especificaciones que delimitan actores, precondiciones, flujos y postcondiciones. Los diagramas no pretenden mostrar cada pantalla, sino las capacidades que condicionan la arquitectura y las pruebas. Las operaciones de lectura se agrupan cuando comparten actor y regla de autorización.

### 5.3.1. Diagrama de Casos de Uso

![Diagrama general de casos de uso por actor y módulo](figuras/fig07_casos_uso_general.png)

Tabla: Catálogo de casos de uso principales
| ID | Nombre | Actor principal | Resultado |
| --- | --- | --- | --- |
| CU-01 | Gestión de identidad, roles y usuarios | Administrador/usuario | Sesión y permisos aplicados |
| CU-02 | Clasificación IDS y consulta de modelos | Analista/servicio IDS | Evento de red clasificado y trazado |
| CU-03 | Procesamiento seguro de telemetría | Nodo/gateway | Telemetría aceptada o rechazo explicado |
| CU-04 | Análisis anti-phishing de URL/correo | Analista | Score y veredicto individual/global |
| CU-05 | Normalización y gestión de alertas | Servicio/analista | Evento y alerta persistidos |
| CU-06 | Historial, informes y ciclo de registros | Analista/administrador | Evidencia consultable y exportable |

![Casos de uso de identidad, roles y administración](figuras/fig08_cu_identidad.png)

Tabla: Especificación CU-01 · Identidad y administración
| Campo | Descripción |
| --- | --- |
| Actores | Usuario, administrador, base de datos de perfiles |
| Precondiciones | Cuenta activa para login; rol admin para gestionar usuarios o borrado físico |
| Flujo principal | Validar credenciales, crear sesión, resolver rol, presentar acciones y registrar operaciones sensibles |
| Flujos alternativos | Credenciales inválidas: denegar; viewer: solo lectura; sin sesión: respuesta 401; rol insuficiente: 403 |
| Postcondiciones | Sesión válida o rechazo; operaciones administrativas quedan auditadas |
| Reglas | Contraseñas verificadas con bcrypt vía pgcrypto; autorización en servidor, no solo en la interfaz |

![Casos de uso de detección de intrusiones y modelos](figuras/fig09_cu_ids.png)

Tabla: Especificación CU-02 · Clasificación IDS y modelos
| Campo | Descripción |
| --- | --- |
| Actores | Analista, cliente Suricata/EVE, servicio FastAPI, Elasticsearch |
| Precondiciones | Modelo, scaler, encoder y nombres de features disponibles |
| Flujo principal | Validar evento, vectorizar, clasificar, normalizar severidad, intentar indexar y devolver resultado |
| Flujos alternativos | Modelo ausente: informar; features incompletas: usar valores por defecto según contrato; ES caído: incluir error |
| Postcondiciones | Resultado con etiqueta, score, latencia y estado de indexación |
| Reglas | KDDTest+ no se utiliza para ajustar selección o umbrales; la métrica oficial se presenta por separado |

![Casos de uso de telemetría IoT protegida](figuras/fig10_cu_iot.png)

Tabla: Especificación CU-03 · Telemetría IoT protegida
| Campo | Descripción |
| --- | --- |
| Actores | ESP32 o simulador, Mosquitto, gateway y Elasticsearch |
| Precondiciones | Claves compartidas configuradas y nodo identificado |
| Flujo principal | Cifrar y firmar, publicar, verificar HMAC, comprobar replay/frecuencia, descifrar y registrar |
| Flujos alternativos | `invalid_hmac`, `replay`, `rate_limited` o `decrypt_fail`; en todos se evita aceptar el payload |
| Postcondiciones | Evento `accepted` con payload o evento de rechazo sin telemetría aceptada |
| Reglas | AES-CCM con tag de 16 bytes; nonce de 12 bytes; frecuencia media máxima 2 Hz en ventana de 10 s |

![Casos de uso de análisis anti-phishing](figuras/fig11_cu_phishing.png)

Tabla: Especificación CU-04 · Análisis anti-phishing
| Campo | Descripción |
| --- | --- |
| Actores | Analista, Next API, FastAPI anti-phishing, clasificador y blocklist |
| Precondiciones | Sesión con escritura desde la web; archivo `.eml` válido o URL entre 3 y 2048 caracteres |
| Flujo principal URL | Extraer features, consultar blocklist, puntuar con modelo/reglas, devolver y guardar historial |
| Flujo principal correo | Validar entrada, analizar cabeceras, extraer/puntuar URLs, calcular global y publicar si procede |
| Flujos alternativos | Servicio no configurado o inaccesible: 503; inválido: 422; demasiado grande: 413; timeout: 504 |
| Postcondiciones | Resultado estructurado, resumen y trazabilidad del análisis |
| Reglas | No se visitan URLs; veredicto phish ≥ 0,7 y suspicious ≥ 0,4; lista conocida implica phish con score 1 |

![Casos de uso de eventos y alertas](figuras/fig12_cu_eventos.png)

Tabla: Especificación CU-05 · Normalización y alertas
| Campo | Descripción |
| --- | --- |
| Actores | Servicio de análisis, Elasticsearch, PostgreSQL y analista |
| Precondiciones | Resultado con veredicto suspicious/phish o evento IDS/IoT que deba registrarse |
| Flujo principal | Construir evento, asignar severidad, publicar en paralelo y devolver estado por destino |
| Flujos alternativos | Sin DSN o librería: omitir PostgreSQL con motivo; ES caído: informar error; clean: no crear evento de correo |
| Postcondiciones | Evento disponible en los destinos accesibles y errores explícitos en la respuesta |
| Reglas | `attack_type=phish_email`; severidad crítica ≥ 0,9, alta ≥ 0,75, media ≥ 0,5 y baja en el resto |

![Casos de uso de informes y control histórico](figuras/fig13_cu_reportes.png)

Tabla: Especificación CU-06 · Historial e informes
| Campo | Descripción |
| --- | --- |
| Actores | Analista, administrador y PostgreSQL |
| Precondiciones | Sesión válida; registros no eliminados lógicamente |
| Flujo principal | Consultar, filtrar, visualizar detalle, generar informe y exportar contenido |
| Flujos alternativos | Restaurar registro; hard delete solo admin y con confirmación; base no disponible: estado de error |
| Postcondiciones | Consulta o informe generado sin alterar datos salvo acción explícita de ciclo de vida |
| Reglas | Consultas activas filtran `deleted_at IS NULL`; cambios administrativos quedan auditados |

### 5.3.3. Diagramas de Alto Nivel

La vista de contexto delimita SIC-ML frente a personas, dispositivos y servicios. Las entradas no confiables —eventos, mensajes y archivos— se convierten en resultados mediante contratos explícitos. PostgreSQL y Elasticsearch cumplen propósitos distintos: el primero conserva entidades e historial con integridad relacional; el segundo facilita búsqueda y visualización de eventos.

![Vista de contexto del sistema, C4 nivel 1](figuras/fig14_contexto.png)

En el nivel de contenedores, la aplicación Next.js constituye el punto de interacción web. Los servicios FastAPI de IDS y phishing exponen análisis especializados; el gateway IoT es un proceso suscriptor a MQTT; y Suricata/Filebeat alimenta la plataforma de observabilidad. Esta distribución física no implica una arquitectura de microservicios: el prototipo conserva un despliegue académico simple y módulos con límites funcionales.

![Vista de contenedores del prototipo, C4 nivel 2](figuras/fig15_contenedores.png)

Tabla: Responsabilidades de los contenedores
| Contenedor | Responsabilidad | Tecnología / puerto | Dependencias principales |
| --- | --- | --- | --- |
| SIC-ML Web | UI, autenticación, historial, informes y adaptación HTTP | Next.js 15, React 19; 3000 | PostgreSQL, IDS y phishing |
| IDS Inference | Clasificar EVE/features y publicar estado del modelo | FastAPI; 8088 | Artefactos ML y Elasticsearch |
| Phishing API | Analizar URL/correo y publicar eventos | FastAPI; 8089 | Modelo, blocklist, ES y PostgreSQL opcional |
| IoT Gateway | Validar y descifrar telemetría | Python, paho-mqtt | Mosquitto y Elasticsearch |
| Observabilidad | Indexar y visualizar eventos | Elasticsearch 8.14.3; Kibana | Suricata, Filebeat y módulos |
| Persistencia relacional | Usuarios, alertas, scans, modelos, informes y auditoría | PostgreSQL; 5432 | Aplicación web y eventos de phishing |

### 5.3.4. Diagramas de Bajo Nivel

El subsistema anti-phishing separa la entrada HTTP, el orquestador, las funciones de extracción, la puntuación y la publicación. `analyze_email()` no reentrena el clasificador: utiliza los artefactos existentes y combina los resultados con las reglas de autenticación. Esta división permite probar extracción y score sin depender de Elasticsearch o PostgreSQL.

![Componentes de bajo nivel del subsistema anti-phishing](figuras/fig16_componentes_phishing.png)

El servicio IDS recibe un objeto EVE-like o un diccionario explícito de features. La vectorización utiliza el orden persistido de atributos y el scaler entrenado. Después de la inferencia se normaliza la salida y se intenta indexar. Una caída de Elasticsearch se registra en la respuesta y no se convierte en una falsa confirmación de almacenamiento.

![Componentes de bajo nivel del servicio IDS](figuras/fig17_componentes_ids.png)

El modelo conceptual identifica entidades que atraviesan los módulos: análisis, hallazgos de URL, autenticación y evento de seguridad. Los puertos representan las dependencias que el núcleo necesita, no clases concretas de infraestructura. En la implementación actual varias entidades se representan como diccionarios y funciones; la figura muestra el modelo de dominio objetivo sin afirmar que todas las clases ya existan.

![Modelo conceptual de clases del núcleo y puertos](figuras/fig18_clases_dominio.png)

Tabla: Correspondencia entre diseño y código actual
| Elemento del diseño | Implementación actual | Grado de separación |
| --- | --- | --- |
| AnalyzeEmail | `phishing/email/analyze_email.py` | Orquestación reutilizable sin FastAPI |
| UrlClassifier | `phishing/url_scoring.py` y `url_clf.joblib` | Función común; dependencia directa de joblib |
| AuthenticationAnalysis | `phishing/email/check_headers.py` | Función independiente de transporte |
| IDS Classification | `ids/inference/service.py` | Endpoint e inferencia coexisten en el módulo |
| EventPublisher | `phishing/events.py` y clientes ES de módulos | Adaptador parcial; no hay interfaz compartida |
| AlertRepository | SQL en `events.py` y `email-server.ts` | Persistencia disponible; falta puerto unificado |
| SecurityEvent | `dashboard/schemas/evento.schema.json` | Contrato común, validación heterogénea |

### 5.3.5. Diagramas de Secuencia

Las secuencias muestran el orden de las interacciones y los límites de responsabilidad. Para simplificar la lectura se omiten algunos retornos triviales, pero se conservan validaciones, persistencia y alternativas que afectan a la confiabilidad.

![Secuencia de autenticación y autorización por rol](figuras/fig19_seq_login.png)

La autenticación consulta el perfil activo y verifica la contraseña en la base. El rol vuelve a comprobarse en las operaciones protegidas; ocultar un botón en React es solamente una ayuda visual. Las rutas de escritura devuelven 401 sin sesión y 403 cuando el rol no tiene permiso.

![Secuencia de análisis y persistencia de una URL](figuras/fig20_seq_url.png)

El análisis de URL recorre un flujo vertical completo: entrada del analista, autorización, llamada al servicio especializado, puntuación, respuesta y persistencia. Si PostgreSQL falla después de obtener el veredicto, la respuesta conserva el análisis y añade una nota de persistencia fallida.

![Secuencia de análisis integral de un correo .eml](figuras/fig21_seq_email.png)

El análisis de correo combina dos dimensiones independientes: autenticación y contenido. El archivo se valida antes de entrar al orquestador; la ejecución se realiza en thread pool y con timeout. El evento se genera únicamente para suspicious/phish, mientras que el historial web se guarda para cualquier veredicto.

![Secuencia de clasificación de un evento de red](figuras/fig22_seq_ids.png)

El servicio IDS mide el tiempo de inferencia desde el inicio de `/classify` hasta formar el resultado. La indexación es posterior a la clasificación y se informa como mejor esfuerzo. El campo `within_5s` permite verificar el objetivo de latencia local sin confundirlo con un acuerdo de nivel de servicio de extremo a extremo.

![Secuencia de telemetría IoT con validación criptográfica](figuras/fig23_seq_iot.png)

La secuencia IoT valida primero el HMAC del blob, luego el nonce y la frecuencia, y finalmente descifra. El orden evita procesar contenido cuando la autenticación falla. Los nonces se mantienen en memoria en el prototipo; por ello, su protección anti-replay es válida durante la ejecución del gateway y requiere persistencia para superar reinicios.

![Secuencia de publicación normalizada de un evento](figuras/fig24_seq_evento.png)

La publicación en Elasticsearch y PostgreSQL se ejecuta en paralelo en el módulo de correo. Cada destino devuelve éxito, omisión o error. El análisis no se invalida por una dependencia externa, pero la respuesta nunca afirma que una alerta existe si no se obtuvo su identificador.

### 5.3.6. Diagramas de Estado

![Máquina de estados del análisis de correo](figuras/fig25_estado_email.png)

La máquina de estados del correo distingue rechazo, análisis completado y publicación. Un timeout o contenido inválido conduce a un error controlado; un correo clean finaliza sin evento; y un resultado de riesgo puede terminar con publicación completa, parcial u omitida, siempre documentada.

![Máquina de estados de persistencia y borrado de una alerta](figuras/fig26_estado_alerta.png)

El segundo modelo representa únicamente el ciclo implementado en persistencia. No se inventan estados de triaje como “en revisión” o “mitigada”, pues el esquema actual no contiene ese campo. Una alerta activa puede eliminarse lógicamente y restaurarse; el borrado físico es terminal y requiere rol administrador.

### 5.3.7. Diagrama de Paquetes

El diagrama de paquetes organiza las dependencias permitidas. La presentación llama a adaptadores de entrada; los casos de uso dependen del dominio y de puertos; y la infraestructura implementa esos puertos. Ninguna entidad del dominio debe importar React, FastAPI, Drizzle, Elasticsearch o paho-mqtt. La dirección de las dependencias es más importante que la cantidad de carpetas.

![Diagrama de paquetes por capas y dependencias permitidas](figuras/fig27_paquetes.png)

Tabla: Paquetes del repositorio y responsabilidad arquitectónica
| Paquete | Contenido | Capa predominante |
| --- | --- | --- |
| `sic-ml-web/app` | Páginas App Router y Route Handlers | Presentación y adaptadores de entrada |
| `sic-ml-web/components` | Componentes de interfaz | Presentación |
| `sic-ml-web/lib` | Acceso a datos, roles, contratos y servicios web | Aplicación e infraestructura |
| `phishing/email` | Cabeceras, extracción y orquestación | Aplicación y políticas de dominio |
| `phishing/features` | Señales léxicas y explicación | Dominio técnico de clasificación |
| `phishing/models` | Modelo entrenado y métricas | Infraestructura de artefactos |
| `ids/ml` | Preprocesamiento, entrenamiento y evaluación | Aplicación ML e infraestructura |
| `ids/inference` | API, vectorización y publicación | Adaptadores y aplicación |
| `iot/gateway` | Validación criptográfica y publicación | Aplicación e infraestructura |
| `dashboard/schemas` | Contrato del evento | Dominio compartido |
| `web-audit` | Auditoría defensiva de recursos propios | Caso de uso y adaptador HTTP |

### 5.3.8. Mapa Navegacional

La navegación parte del acceso y conduce al dashboard. Las opciones se filtran según rol: Equipo solo aparece para administrador; Auditoría para administrador y analista; las demás vistas permiten lectura según la política. En Phishing se integran el análisis de URL y el de correo con un historial persistente.

![Mapa navegacional de SIC-ML Web](figuras/fig28_navegacion.png)

Tabla: Rutas de presentación y contenido
| Ruta | Contenido principal | Acciones destacadas | Rol |
| --- | --- | --- | --- |
| `/login` y `/register` | Acceso y registro | Iniciar sesión o crear cuenta viewer | Público |
| `/dashboard` | Resumen operativo | Consultar módulos y actividad | Todos los roles |
| `/alerts` | Alertas y severidades | Consultar y gestionar ciclo de registros | Todos; escritura restringida |
| `/devices` | Nodos IoT y estado | Consultar última conexión y metadatos | Todos; escritura restringida |
| `/phishing` | URL, correo e historial | Analizar, puntuar y crear alerta | Lectura general; escritura admin/analista |
| `/models` | Estado y métricas ML | Revisar artefacto activo y evaluación | Todos los roles |
| `/reports` | Informes históricos | Generar y exportar | Todos; creación restringida |
| `/audit` | Trazabilidad de acciones | Consultar actor, entidad y detalles | Admin/analista |
| `/equipo` | Usuarios y credenciales | Crear, editar y restablecer | Admin |
| `/settings` | Preferencias y configuración | Ajustar opciones permitidas | Todos los roles |

La coherencia entre navegación y autorización se valida con `lib/roles.ts`, pero la seguridad final reside en cada Route Handler. Un enlace oculto nunca se considera una barrera suficiente.

## 5.4. Arquitectura de Software

La arquitectura responde a cuatro impulsores: integrar entradas heterogéneas, mantener las reglas independientes de los frameworks, probar sin servicios externos y permitir cambios de tecnología sin reescribir el dominio. Se adopta una arquitectura lógica por capas complementada con hexagonal. La primera establece niveles de responsabilidad; la segunda fija la regla de dependencia alrededor del núcleo.

### 5.4.1. Decisiones Arquitectónicas

Tabla: Registro de decisiones de arquitectura (ADR resumido)
| ADR | Decisión | Motivación | Consecuencia |
| --- | --- | --- | --- |
| ADR-01 | Monolito web modular con servicios especializados | Reducir complejidad operativa del laboratorio | No se afirma escalado independiente de microservicios |
| ADR-02 | PostgreSQL y Elasticsearch con propósitos separados | Combinar historial relacional y observabilidad | Se informa consistencia y estado por destino |
| ADR-03 | Contrato `sicml.event.v1` | Evitar que cada consumidor conozca formatos internos | Adaptadores deben conservar campos requeridos |
| ADR-04 | Modelos como artefactos cargados, no reentrenados por petición | Separar experimentación e inferencia | Manifiesto y métricas forman parte del despliegue |
| ADR-05 | Publicación de mejor esfuerzo | Mantener el análisis disponible ante fallos externos | Nunca se oculta una escritura fallida |
| ADR-06 | Capas más puertos/adaptadores | Facilitar mantenimiento y pruebas | Algunas dependencias actuales requieren refactorización |
| ADR-07 | Datos sintéticos y entorno autorizado | Proteger a terceros y hacer reproducible el proyecto | Resultados limitados al laboratorio |

### 5.4.2. Arquitectura por Capas

![Arquitectura lógica por capas del sistema](figuras/fig30_capas.png)

La capa de presentación transforma los resultados en información comprensible y nunca decide por sí sola el veredicto. Los adaptadores de entrada validan transporte, autenticación, tamaño y formato. La aplicación coordina los pasos del caso de uso. El dominio concentra conceptos y políticas estables. La infraestructura implementa acceso a bases, servicios, archivos y modelos.

Tabla: Responsabilidades y reglas de cada capa
| Capa | Responsabilidades | Puede depender de | No debe contener |
| --- | --- | --- | --- |
| Presentación | Formularios, tablas, veredictos, navegación y estados de carga | Contratos de aplicación | Reglas de score o SQL |
| Adaptadores de entrada | HTTP/MQTT, validación, autenticación, serialización y errores | Casos de uso y DTO | Consultas a modelos desde el componente visual |
| Aplicación | Orquestar análisis, transacciones, timeouts y publicación | Dominio y puertos | Detalles de conexión o consultas nativas |
| Dominio | Entidades, veredictos, severidad, reglas y evento común | Ninguna tecnología externa | React, FastAPI, SQL o clientes ES |
| Infraestructura | PostgreSQL, Elasticsearch, MQTT, SMTP, joblib y archivos | Puertos del núcleo | Decisiones de negocio duplicadas |

La numeración de la figura es conceptual y no obliga a que cada petición atraviese cinco procesos físicos. En el prototipo, una Route Handler y una función Python pueden pertenecer a capas distintas dentro del mismo servicio. Esta distinción evita confundir capas lógicas con niveles de despliegue.

### 5.4.3. Arquitectura Hexagonal

![Arquitectura hexagonal del núcleo, puertos y adaptadores](figuras/fig31_hexagonal.png)

El centro contiene los conceptos que permanecerían aunque cambiara el framework: `SecurityEvent`, `Verdict`, `Severity`, hallazgos y políticas de puntuación. Los casos de uso necesitan servicios externos a través de puertos. Los adaptadores de entrada invocan los casos de uso y los adaptadores de salida implementan los puertos requeridos. La inversión de dependencia impide que el núcleo conozca el proveedor.

![Contratos de puertos y adaptadores reemplazables](figuras/fig32_puertos_adaptadores.png)

Tabla: Puertos del diseño objetivo y adaptadores
| Puerto | Contrato conceptual | Adaptador real o cercano | Adaptador de prueba / propuesto |
| --- | --- | --- | --- |
| UrlClassifier | `score(url) → UrlResult` | `url_scoring.score_url` con blocklist/modelo/reglas | Clasificador fijo para casos límite |
| EmailParser | `parse(bytes) → Message` | `BytesParser(policy.default)` | Mensajes `.eml` de muestra |
| IdsModelGateway | `classify(features) → Prediction` | Artefacto joblib/Keras según manifiesto | Modelo simulado con probabilidad conocida |
| EventPublisher | `publish(event) → PublishReport` | Elasticsearch y log de módulos | Publicador en memoria; ya se desactiva en tests |
| AlertRepository | `save(event) → alert_id` | `psycopg` y SQL de Next.js | Repositorio en memoria propuesto |
| ScanRepository | `save(analysis) → scan_id` | `scans` mediante Drizzle/SQL | Repositorio transaccional propuesto |
| TelemetrySource | Mensajes MQTT validados | paho-mqtt y Mosquitto | Generador de sobres sintéticos |
| AuditRepository | `append(action) → void` | Tabla `audit_logs` | Registro en memoria propuesto |

Los puertos no deben convertirse en una copia de cada método del proveedor. Sus contratos se diseñan alrededor de la necesidad del caso de uso y devuelven resultados comprensibles por el núcleo. Por ejemplo, `EventPublisher` devuelve un informe por destino en lugar de propagar una excepción específica de Elasticsearch.

### 5.4.4. Integración de Capas y Hexagonal

Los dos estilos se aplican en dimensiones distintas. En la capa de aplicación se ubican los casos de uso y los puertos; el dominio ocupa el hexágono interior; la infraestructura contiene adaptadores de salida; y los adaptadores de entrada conectan la presentación o los protocolos con la aplicación. Por tanto, no es incorrecto hablar de “capa de infraestructura” y “adaptador PostgreSQL”: el primer término ubica la responsabilidad y el segundo explica cómo se invierte la dependencia.

Tabla: Brecha entre implementación actual y arquitectura objetivo
| Aspecto | Situación actual verificada | Diseño objetivo | Prioridad de mejora |
| --- | --- | --- | --- |
| Dominio | Funciones y diccionarios distribuidos | Tipos y políticas compartidas sin frameworks | Alta |
| HTTP e inferencia IDS | Coexisten en `ids/inference/service.py` | Separar `ClassifyFlow` del endpoint | Alta |
| Publicación | Clientes ES creados en varios módulos | Puerto común y adaptadores configurables | Media |
| Persistencia | SQL en Route Handlers y `events.py` | Repositorios detrás de puertos | Media |
| Validación del evento | JSON Schema y construcción por módulo | Validación común antes de publicar | Alta |
| Pruebas | Phishing aislado de destinos externos | Dobles de puertos para todos los módulos | Media |
| Configuración | Variables de entorno por servicio | Composición de dependencias en un único punto | Media |

La arquitectura objetivo se alcanza por refactorización incremental, sin detener las entregas. Primero se definen tipos y pruebas de caracterización; después se extraen puertos; finalmente se mueven clientes externos a adaptadores. Este orden evita una reescritura total y permite comprobar que el comportamiento observable se mantiene.

### 5.4.5. Arquitectura de Despliegue

![Diagrama de despliegue del laboratorio](figuras/fig29_despliegue.png)

El despliegue de referencia utiliza un host local con procesos Python, Next.js, PostgreSQL y contenedores para observabilidad y mensajería. Suricata requiere Linux e interfaz real para el perfil `linux-ids`; en otros entornos se valida el pipeline con eventos de ejemplo. Los nodos ESP32 se comunican por Wi-Fi con Mosquitto y el gateway comparte las claves configuradas.

Tabla: Recursos de despliegue y configuración
| Recurso | Valor de referencia | Variable / condición |
| --- | --- | --- |
| Aplicación web | `http://localhost:3000` | `DATABASE_URL`, `IDS_INFERENCE_URL`, `PHISHING_API_URL` |
| Servicio IDS | Puerto 8088 | `ELASTICSEARCH_URL` y artefactos `ids/ml/artifacts` |
| Servicio phishing | Puerto 8089 | `PHISHING_API_KEY`, `PHISHING_EML_MAX_BYTES`, `PHISHING_EMAIL_TIMEOUT` |
| Elasticsearch / Kibana | Puertos 9200 / 5601 | Docker Compose `ids/docker-compose.yml` |
| PostgreSQL | Base `sic_ml`, puerto 5432 | Scripts `sic-ml-web/postgres-local` en orden |
| MQTT | Puerto 1883, tópico `sicml/sensors` | `MQTT_HOST`, `MQTT_PORT`, claves IoT |
| Publicación de eventos | Índice `sicml-events` | `PHISHING_EVENTS_ES`, `PHISHING_EVENTS_PG` |

### 5.4.6. Arquitectura de Datos

El modelo relacional conserva siete entidades principales. `profiles` se relaciona con dispositivos, alertas, análisis, modelos, informes y auditoría mediante claves foráneas opcionales. Los atributos JSONB almacenan resultados variables sin perder los campos relacionales necesarios para filtrar y ordenar. Las vistas `v_*_active` y las consultas explícitas excluyen registros eliminados lógicamente.

![Modelo entidad–relación simplificado de PostgreSQL](figuras/fig33_modelo_datos.png)

Tabla: Diccionario de entidades principales
| Entidad | Propósito | Campos relevantes | Regla de integridad / ciclo |
| --- | --- | --- | --- |
| profiles | Usuarios y roles | id, email, role, is_active | Email único; rol admin/analista/viewer |
| devices | Nodos IoT | node_id, status, last_seen_at, metadata | node_id único; propietario opcional |
| alerts | Alertas de módulos | module, attack_type, severity, score, payload | Severidad enum; autor y fechas |
| scans | Historial de análisis | target_url, scan_type, status, risk_level, findings | URL/correo y resultados JSONB |
| models | Registro de modelos | name, version, algorithm, metrics, is_deployed | Métricas y despliegue explícito |
| reports | Informes generados | report_type, summary, content | Contenido JSONB y autor |
| audit_logs | Trazabilidad de acciones | actor_id, action, entity_table, entity_id, details | Fecha obligatoria; actor opcional |

Todas las entidades importantes incluyen `created_at`, `updated_at`, `deleted_at` e `is_active`. Los triggers actualizan `updated_at`. El borrado lógico no equivale a anonimización ni elimina copias de seguridad; una política de retención real debe contemplar esos aspectos.

### 5.4.7. Contratos de API

Tabla: Endpoints principales y responsabilidades
| Servicio | Método y ruta | Entrada | Salida / errores relevantes |
| --- | --- | --- | --- |
| IDS | GET `/health/models` | Sin cuerpo | Modelo activo, artefacto y métricas |
| IDS | POST `/classify` | EVE-like o features numéricas | Evento, score, latencia e indexación |
| Phishing | GET `/health` | Sin cuerpo | Modelo, blocklist y límite `.eml` |
| Phishing | POST `/check-url` | JSON `url` | Veredicto, score, fuente, features y notas |
| Phishing | POST `/analyze-email` | Multipart `file` o JSON `eml_base64` | Autenticación, URLs, score global, evento |
| Web | POST `/api/phishing` | JSON `url`, sesión con escritura | Reenvía análisis y guarda scan/auditoría |
| Web | POST `/api/phishing/email` | Multipart `file`, sesión con escritura | Reenvía `.eml`, guarda historial y alerta |
| Web | POST `/api/phishing/email/alert` | JSON `scan_id` | Alerta nueva o existente, idempotente |
| Web | GET `/api/models/health` | Configuración IDS | Estado del servicio y modelos |
| Web | POST `/api/soft-delete` | Entidad, id y acción autorizada | Borrado lógico, restauración o físico |

La API de phishing aplica límite de 10 MB por defecto, timeout de 20 s y clave opcional `x-api-key`. Los códigos 400, 401, 413, 415, 422 y 504 distinguen errores de forma, autenticación, tamaño, tipo, contenido y tiempo. La aplicación web traduce fallos del upstream sin exponer trazas internas al usuario.

### 5.4.8. Contrato de Evento Normalizado

![Flujo de normalización y persistencia de eventos](figuras/fig34_normalizacion.png)

Tabla: Campos del evento `sicml.event.v1`
| Campo | Obligatoriedad | Semántica | Ejemplo |
| --- | --- | --- | --- |
| `schema` | Requerido, constante | Versión del contrato | `sicml.event.v1` |
| `@timestamp` | Opcional en esquema, recomendado | Fecha UTC del evento | `2026-11-20T12:00:00Z` |
| `module` | Requerido | Módulo ids, iot, phishing o web | `phishing` |
| `event_type` | Requerido | Actividad que produjo el evento | `email_analysis` |
| `attack_type` | Requerido | Categoría de riesgo o clasificación | `phish_email` |
| `severity` | Requerido | critica, alta, media o baja | `alta` |
| `score` | Opcional | Puntuación numérica del análisis | `0.86` |
| `source` | Opcional | Origen funcional | `email_analysis` |
| `raw` | Opcional | Resumen defensivo y motivos | URLs peligrosas y fallos auth |
| `payload` | Opcional | Datos específicos del módulo | request_id, asunto, remitente |

La severidad de correo se calcula por score: crítica desde 0,90, alta desde 0,75, media desde 0,50 y baja por debajo. La tabla `alerts` utiliza el mismo enum. La publicación conserva el análisis aunque uno de los destinos falle y añade el error correspondiente a la respuesta.

### 5.4.9. Arquitectura de Machine Learning y Seguridad IoT

![Pipeline reproducible de Machine Learning para IDS](figuras/fig35_pipeline_ids.png)

El preprocesamiento IDS elimina duplicados, transforma la etiqueta a dos clases, aplica one-hot a `protocol_type`, `service` y `flag`, y escala atributos. La división interna es estratificada 70/15/15 con semilla 42. Random Forest se ajusta con búsqueda aleatoria y validación cruzada; SVM lineal actúa como baseline; el MLP utiliza capas ocultas de 64 y 32 neuronas, ReLU, Adam y parada temprana.

> **Trazabilidad del despliegue.** El entrenamiento selecciona Random Forest por F1 de validación, pero el manifiesto actual apunta a `neural_net_sklearn` y el SQL `006_activate_neural_network.sql` registra una activación manual del MLP. Por tanto, el documento no afirma que el MLP fue seleccionado automáticamente por el pipeline. La activación manual debe conservarse como decisión de despliegue y requiere justificación operativa documentada.

![Pipeline de análisis anti-phishing de correo](figuras/fig36_pipeline_phishing.png)

El clasificador de URLs emplea Random Forest con 300 árboles y `class_weight=balanced`, entrenado sobre el CSV de laboratorio y un dataset sintético generado. Las señales incluyen longitud, HTTPS, subdominios, IP, puerto, entropía, marcas, typosquatting y otras características léxicas. El score final combina blocklist, modelo y reglas; no visita el destino.

![Sobre criptográfico de la telemetría IoT](figuras/fig37_criptografia_iot.png)

La protección IoT utiliza AES-128-CCM para confidencialidad y autenticación del cifrado, y HMAC-SHA256 sobre el blob antes de descifrar. El gateway mantiene nonces y frecuencias en memoria. Esta implementación es apropiada para demostrar el mecanismo, pero necesita almacenamiento persistente de nonces, rotación de claves y protección de secretos para un entorno real.

## 5.5. Implementación del Prototipo

Tabla: Tecnologías utilizadas y justificación
| Área | Tecnología | Uso concreto en el proyecto |
| --- | --- | --- |
| Lenguaje de análisis | Python 3.10+ | Pipelines ML, APIs, gateway y auditoría |
| Servicios | FastAPI, Pydantic y Uvicorn | IDS en 8088 y phishing en 8089 |
| Machine Learning | scikit-learn, NumPy, pandas y joblib | RF, SVM, MLP, features y artefactos |
| Correo | `email.parser`, BeautifulSoup y `html` | Parseo MIME, extracción HTML y entidades |
| Web | Next.js 15.5.28, React 19 y TypeScript | App Router, Route Handlers y dashboard |
| Persistencia | PostgreSQL, SQL y Drizzle | Entidades, historial, auditoría y borrado |
| Observabilidad | Elasticsearch, Kibana, Filebeat y Suricata | Eventos EVE, índice y visualización |
| IoT | ESP32, Mosquitto, paho-mqtt y `cryptography` | Telemetría, AES-CCM, HMAC y anti-replay |
| Calidad | pytest, TypeScript y ESLint | Pruebas unitarias/API y revisión estática |

### 5.5.1. Reglas de Puntuación de URL y Correo

Tabla: Composición del score global de correo
| Elemento | Regla implementada | Interpretación |
| --- | --- | --- |
| Score por URL | Clasificador +0,25 por texto visible de otro dominio +0,20 por ofuscación; tope 1 | Añade señales contextuales al score base |
| `url_max_score` | Máximo score de las URLs; 0 si no hay enlaces | La evidencia más peligrosa domina el contenido |
| `auth_risk` | DMARC fail 0,45 + SPF fail 0,25 + DKIM fail 0,25 + Reply-To distinto 0,20 + Return-Path distinto 0,10 | Riesgo de autenticación y coherencia |
| Tope de autenticación | `auth_risk` máximo 0,65 | Cabeceras solas no producen veredicto phish |
| Combinación | +0,15 si URL máxima ≥0,4 y auth_risk ≥0,25; tope 1 | Refuerza contenido dudoso con autenticación fallida |
| Veredicto global | phish ≥0,7; suspicious ≥0,4; clean en el resto | Decisión explicada mediante motivos |

La verificación de cabeceras lee resultados declarados en `Authentication-Results`, `ARC-Authentication-Results` y `Received-SPF`. No realiza una validación criptográfica DKIM independiente ni consulta DNS en tiempo real. En consecuencia, el resultado representa la autenticación **declarada en el archivo** y puede estar ausente o ser manipulada si el correo no procede de una cadena confiable.

### 5.5.2. Manejo de Errores y Degradación

Las entradas se validan antes del análisis: tipo de contenido, extensión, tamaño y cabeceras mínimas. El orquestador se ejecuta con límite temporal y los errores se devuelven como JSON con `detail` y `request_id`. El análisis de correo registra duración total, veredicto, score, cantidad de URLs, tamaño y estado de publicación.

Elasticsearch y PostgreSQL son destinos de mejor esfuerzo en el servicio anti-phishing. Si no existe `DATABASE_URL` o `psycopg`, PostgreSQL se omite con un motivo; si Elasticsearch no responde, el error se acota y se incluye en la respuesta. La web puede crear la alerta cuando el servicio Python no lo hizo y el score alcanza 0,75; el botón manual es idempotente para análisis ya guardados.

## 5.6. Diseño de Seguridad

Tabla: Controles de seguridad por capa
| Capa | Control | Evidencia |
| --- | --- | --- |
| Presentación | Navegación filtrada por rol y formularios con límites | `lib/roles.ts`, paneles y mapa navegacional |
| API web | Sesión, rol en servidor, validación Zod y timeout | Route Handlers de phishing, usuarios y borrado |
| Servicio Python | API key opcional, Pydantic, límite de archivo y timeout | `phishing/api.py` |
| Dominio | Umbrales, severidad y estados explícitos | `url_scoring`, `analyze_email`, `events` |
| Infraestructura | Consultas parametrizadas, JSONB, claves foráneas y borrado lógico | SQL y Drizzle |
| IoT | AES-CCM, HMAC, nonce y frecuencia | Firmware y gateway |
| Observabilidad | request_id, duración, veredicto y errores de destino | Log JSON por análisis |

Tabla: Análisis de amenazas STRIDE y tratamiento
| Amenaza | Ejemplo en el sistema | Control actual | Pendiente antes de producción |
| --- | --- | --- | --- |
| Spoofing | Suplantación de usuario o remitente | Sesión, bcrypt y análisis SPF/DKIM/DMARC declarado | MFA, validación DKIM independiente y cadena confiable |
| Tampering | Modificación de telemetría o eventos | HMAC, AES-CCM y consultas parametrizadas | TLS extremo a extremo y firma de registros |
| Repudiation | Usuario niega una acción | `audit_logs` con actor, entidad y fecha | Política de retención y protección de logs |
| Information disclosure | Correos, IPs o claves expuestos | Variables de entorno y datos de laboratorio | Cifrado, secret manager, minimización y anonimización |
| Denial of service | Archivo enorme, flooding MQTT o servicio lento | Límite 10 MB, 300 URLs, timeout y 2 Hz | Rate limiting global, cuotas y colas persistentes |
| Elevation of privilege | Viewer invoca una escritura directa | Verificación de rol en servidor | Pruebas completas de autorización y revisión periódica |

Los controles actuales no eliminan todas las amenazas. El entorno Elasticsearch de laboratorio desactiva seguridad para simplificar la práctica y las claves IoT predeterminadas deben sustituirse. Estas configuraciones no se recomiendan para producción y se señalan expresamente como deuda técnica.

## 5.7. Recursos y Estimación Económica

La siguiente estimación es referencial para planificación académica. No representa facturas, gastos ejecutados ni una cotización vigente. El coste de desarrollo se calcula con 240 horas a una tarifa didáctica de 25 BOB/h para hacer visible el esfuerzo; no constituye una valoración comercial del proyecto.

Tabla: Estimación referencial de recursos
| Recurso | Cantidad y supuesto | Coste unitario (BOB) | Subtotal (BOB) |
| --- | --- | --- | --- |
| ESP32 DevKit | 2 unidades | 150 | 300 |
| Sensor DHT22 | 1 unidad | 120 | 120 |
| Sensor PIR HC-SR501 | 1 unidad | 90 | 90 |
| Fuente 5 V y cables | 1 conjunto | 150 | 150 |
| Gateway | PC existente | 0 | 0 |
| Software y datasets | Software abierto y recursos académicos | 0 | 0 |
| Conectividad y energía de laboratorio | Estimación global | 200 | 200 |
| Impresión y documentación | Estimación global | 250 | 250 |
| Desarrollo y evaluación | 240 h × 25 BOB/h | 25 | 6.000 |
| **Subtotal** |  |  | **7.110** |
| Contingencia | 10 % del subtotal |  | 711 |
| **Total estimado** |  |  | **7.821** |

No se calcula retorno de inversión porque no hay una operación institucional ni una línea base de pérdidas evitadas. La evaluación económica se limita a demostrar que el prototipo puede construirse con recursos accesibles y a identificar el principal coste: tiempo de ingeniería y evaluación.

## 5.8. Verificación, Validación y Resultados

La verificación comprueba que los componentes producen las salidas especificadas; la validación revisa que esas salidas respondan al objetivo dentro del laboratorio. Las pruebas se organizan en tres niveles: unitarias, integración y aceptación. No se utiliza una sola métrica para declarar que todo el sistema es correcto.

![Pirámide de pruebas del prototipo](figuras/fig43_piramide_pruebas.png)

Tabla: Atributos de calidad y evidencia de evaluación
| Atributo ISO/IEC 25010 | Mecanismo | Evidencia disponible | Límite |
| --- | --- | --- | --- |
| Adecuación funcional | Flujos URL, correo, IDS, IoT y persistencia | Requisitos, APIs y pruebas | Cobertura desigual entre módulos |
| Eficiencia de desempeño | Timeout y medición de inferencia | `within_5s`, duración y benchmark | Sin prueba de carga concurrente |
| Compatibilidad | JSON Schema y APIs HTTP/MQTT | Contratos y publicación | Validación común pendiente |
| Usabilidad | Panel, estados, resumen y errores claros | Mapa navegacional y componentes | Sin estudio formal con usuarios |
| Fiabilidad | Mejor esfuerzo y errores explícitos | Estado por destino y timeout | Sin alta disponibilidad ni recuperación distribuida |
| Seguridad | RBAC, validación, cifrado y auditoría | Código y revisión STRIDE | Endurecimiento de producción pendiente |
| Mantenibilidad | Capas, funciones reutilizables y pruebas | Paquetes y brecha hexagonal | Puertos compartidos por completar |
| Portabilidad | Configuración local y contenedores | Guías y Docker Compose | Suricata depende de Linux para captura real |

### 5.8.1. Resultados del Modelo IDS

Tabla: Métricas IDS en test interno y prueba oficial KDDTest+
| Modelo | F1 validación interna | F1 test interno | Accuracy oficial | Precisión attack oficial | Recall attack oficial | F1 attack oficial |
| --- | --- | --- | --- | --- | --- | --- |
| Random Forest | 0,998976 | 0,999033 | 0,763529 | 0,968290 | 0,604379 | 0,744231 |
| SVM lineal | 0,971451 | 0,974438 | 0,748270 | 0,915679 | 0,614354 | 0,735345 |
| MLP [64,32] | 0,995340 | 0,995281 | 0,814762 | 0,968605 | 0,697187 | 0,810784 |

![Comparación de F1 IDS entre test interno y KDDTest+ oficial](figuras/fig38_metricas_ids.png)

La diferencia entre ambos conjuntos es sustancial. El MLP alcanza el mejor accuracy y F1 de ataque en KDDTest+, pero su recall oficial de 0,697187 indica que no detecta aproximadamente el 30,3 % de los ataques de ese archivo. Random Forest presenta la mayor F1 interna, pero menor recall oficial. En consecuencia, el resultado no justifica afirmar una detección cercana al 100 % en condiciones reales.

![Matrices de confusión de los modelos IDS en KDDTest+](figuras/fig39_confusion_ids.png)

La prueba oficial contiene 22.544 registros y su SHA-256 se conserva en la evidencia. El MLP obtiene 8.947 ataques correctamente clasificados y 3.886 ataques clasificados como normales; además, 290 registros normales se clasifican como ataque y 9.421 como normales. Estos valores se interpretan con las etiquetas `attack/normal` de la matriz y no se intercambian con las clases del dataset de phishing.

La caída entre evaluación interna y oficial evidencia cambio de distribución y las limitaciones conocidas de NSL-KDD. Antes de una implantación se requiere recolectar tráfico autorizado y representativo, revisar clases modernas, repetir la evaluación temporal y controlar falsos negativos. El servicio conserva ambas métricas para que el usuario no reciba únicamente la cifra favorable.

### 5.8.2. Resultados del Clasificador Anti-Phishing

El archivo `phishing/models/metrics.json` registra F1 = 1,0 en un test de 171 URLs: 83 legítimas y 88 de phishing, todas clasificadas correctamente. El objetivo de laboratorio F1 ≥ 0,90 se cumple en esa partición. Sin embargo, el entrenamiento combina un CSV de ejemplo y datos sintéticos generados por el propio proyecto; por ello, el valor puede reflejar patrones aprendidos del generador y no la diversidad de campañas reales.

![Matriz de confusión del dataset sintético anti-phishing](figuras/fig40_phishing_matriz.png)

Este resultado se utiliza para verificar el pipeline y la integración, no para declarar un clasificador universal. Una evaluación futura debe emplear fuentes autorizadas como PhishTank o datasets académicos, separar los datos por dominio y fecha, evitar duplicados entre train y test y comparar contra reglas y blocklist de forma independiente.

### 5.8.3. Resultados del Benchmark IoT

Tabla: Sobrecoste de protección medido en el simulador IoT
| Medida | Sin protección | Con AES-CCM + HMAC + sobre | Diferencia |
| --- | --- | --- | --- |
| Tamaño del mensaje | 56 bytes | 116 bytes | +60 bytes (+107,1 %) |
| Tiempo de operación en PC | 0,0000587 ms | 0,0074113 ms | +0,0073526 ms |
| Consumo energético ESP32 | No medido | No medido | Pendiente con INA219 o equivalente |

![Sobrecoste de tamaño medido en el simulador IoT](figuras/fig41_overhead_iot.png)

El aumento de tamaño se explica por nonce, tag criptográfico, HMAC y codificación del sobre. La latencia registrada es una micro-medición en PC y no incluye red, broker, sensor ni ejecución en ESP32; no debe convertirse en una afirmación de latencia extremo a extremo. El archivo conserva además una nota explícita para medir energía, que permanece pendiente.

### 5.8.4. Pruebas Automatizadas y Análisis Estático

Tabla: Evidencia de ejecución de pruebas
| Ámbito | Comando o evidencia | Resultado | Alcance |
| --- | --- | --- | --- |
| Extracción de URLs | `python -m pytest phishing/tests/test_extract_urls.py` | 6 pruebas del conjunto total | Normalización, deduplicación, HTML, entidades y tope |
| Orquestador y eventos | `python -m pytest phishing/tests/test_analyze_email.py` | 7 pruebas del conjunto total | Muestras, scores, entradas inválidas y evento |
| API de phishing | `python -m pytest phishing/tests/test_api.py` | 16 pruebas del conjunto total | Multipart, base64, errores, límite, timeout y API key |
| Conjunto anti-phishing | `python -m pytest phishing/tests -q` | **29 pruebas superadas** | Sin publicar en servicios reales |
| Tipado web | `tsc --noEmit` en `sic-ml-web` | Sin errores de TypeScript | Proyecto web completo |
| Revisión estática | ESLint sobre rutas y componentes nuevos | Sin errores | Archivos de análisis de correo y phishing |
| Evento normalizado | `build_event()` frente a campos y enums del esquema | Campos requeridos y valores válidos | Módulo phishing y ataque `phish_email` |

Las pruebas desactivan `PHISHING_EVENTS_ES` y `PHISHING_EVENTS_PG`, por lo que no escriben en infraestructura real. La ejecución de TypeScript y ESLint complementa la verificación, pero no sustituye pruebas de comportamiento del navegador ni de integración con PostgreSQL y Elasticsearch.

### 5.8.5. Pruebas con Correos de Ejemplo

Tabla: Resultados del análisis de correos de muestra
| Muestra | Autenticación / contenido | URLs | Score | Veredicto y evento |
| --- | --- | --- | --- | --- |
| `phish_paypal.eml` | SPF fail, DKIM none, DMARC fail; dominio en blocklist y enlace engañoso | 5 totales, 3 phish | 1,0000 | phish; evento crítica |
| `legit_newsletter.eml` | SPF/DKIM/DMARC pass | 3 legítimas | 0,1833 | clean; sin evento |
| `plain_no_links.eml` | Texto simple sin enlaces | 0 | 0,0000 | clean; sin evento |
| `invalid.eml` | Sin cabeceras mínimas | No analizado | No aplica | HTTP 422 con request_id |
| Archivo mayor de 10 MB | Excede límite | Rechazado antes de analizar | No aplica | HTTP 413 |
| Análisis que supera timeout | Demora simulada en prueba | Interrumpido por límite | No aplica | HTTP 504 |

La muestra de phishing combina quoted-printable, base64, URL ofuscada, texto visible que apunta a otro dominio, una dirección IP y dominios de remitente incoherentes. Estas características permiten comprobar que el extractor y el orquestador no dependen de una única señal.

### 5.8.6. Casos de Prueba de Caja Negra

Tabla: Casos de prueba funcionales y su condición
| ID | Escenario | Entrada / acción | Resultado esperado | Condición |
| --- | --- | --- | --- | --- |
| PN-01 | URL de phishing conocida | Dominio incluido en blocklist | phish, score 1 y fuente blocklist | Ejecutada en conjunto API/funcional |
| PN-02 | URL con apariencia de marca | Subdominio que contiene marca fuera del registrable | Señal `brand_mismatch` y explicación | Cubierta por reglas/features |
| PN-03 | Correo legítimo | `legit_newsletter.eml` | clean y sin evento | Ejecutada |
| PN-04 | Correo phishing | `phish_paypal.eml` | phish, URLs peligrosas y evento | Ejecutada |
| PN-05 | Ofuscación | `hxxps://evil[.]com` | URL normalizada y marca `obfuscated` | Ejecutada |
| PN-06 | Texto señuelo | href de un dominio y texto de otro | `text_mismatch=true` | Ejecutada |
| PN-07 | JSON inválido | Base64 mal formado | HTTP 422 | Ejecutada |
| PN-08 | Sin campo archivo | Multipart con campo distinto | HTTP 400 | Ejecutada |
| PN-09 | Tipo no soportado | PDF o `.msg` | HTTP 415 | Ejecutada |
| PN-10 | API key incorrecta | Cabecera inválida | HTTP 401 | Ejecutada |
| PN-11 | Modelo IDS no cargado | Servicio sin artefacto | Mensaje de modelo no entrenado | Diseñada; requiere escenario aislado |
| PN-12 | MQTT con HMAC inválido | Sobre alterado | Estado `invalid_hmac` | Diseñada para gateway |
| PN-13 | MQTT repetido | Mismo nodo y nonce | Estado `replay` | Diseñada para gateway |
| PN-14 | Flooding MQTT | Frecuencia media mayor a 2 Hz | Estado `rate_limited` | Diseñada para gateway |
| PN-15 | Viewer intenta escribir | Sesión viewer y análisis | HTTP 403 | Diseñada para integración web |
| PN-16 | Elasticsearch caído | Publicación de evento | Resultado conservado e informe de error | Cubierta parcialmente por diseño/mejor esfuerzo |
| PN-17 | Restaurar registro | Registro con borrado lógico | `deleted_at` nulo e `is_active=true` | Diseñada para integración DB |
| PN-18 | Auditoría web sin HTTPS | URL HTTP propia | Hallazgo de sitio sin HTTPS | Diseñada con servidor local |

Los casos marcados como diseñados forman parte del plan de validación pendiente y no se contabilizan como pruebas superadas. Esta separación evita confundir cobertura documental con ejecución real.

## 5.9. Trazabilidad del Diseño

Tabla: Trazabilidad entre objetivos, requisitos, arquitectura y validación
| Objetivo | Requisitos | Componentes / decisiones | Evidencia de validación |
| --- | --- | --- | --- |
| OE1 | RF-01/02; RNF-04/08 | Capas, RBAC, ADR y mapa de paquetes | TypeScript, ESLint y matriz de requisitos |
| OE2 | RF-05/06/07 | Pipeline IDS, artefactos y manifiesto | Métricas internas/oficiales y matrices |
| OE3 | RF-17/18 | Sobre AES-CCM/HMAC y gateway | Benchmark; pruebas MQTT diseñadas |
| OE4 | RF-08 a RF-13 | Extractor, orquestador, clasificador y reglas | 29 pruebas y correos de muestra |
| OE5 | RF-14/15/16/19/21 | `sicml.event.v1`, ES, PostgreSQL y auditoría | Evento validado y respuestas por destino |
| OE6 | RNF-01/02/03/06/07/10 | Timeouts, logging, límites y pruebas | pytest, TypeScript, ESLint y logs |

Tabla: Limitaciones y trabajo pendiente
| Limitación | Efecto en la validez | Acción recomendada |
| --- | --- | --- |
| NSL-KDD es antiguo y presenta cambio de distribución | No permite extrapolar F1 a tráfico actual | Evaluar CIC-IDS2017 y capturas propias etiquetadas |
| Dataset de phishing parcialmente sintético | F1 de laboratorio puede ser optimista | Incorporar fuentes reales autorizadas y separación temporal |
| Autenticación de correo leída de cabeceras | Un archivo puede contener resultados no confiables | Validar DKIM/SPF/DMARC con cadena de recepción confiable |
| Nonces IoT en memoria | Reiniciar el gateway pierde historial anti-replay | Persistencia con expiración y manejo distribuido |
| Energía y latencia física no medidas | Benchmark no representa consumo del nodo | Medición con INA219 y prueba extremo a extremo |
| Puertos hexagonales incompletos | Algunos casos de uso dependen de infraestructura | Refactor incremental con pruebas de caracterización |
| Sin prueba de carga global | No se conoce capacidad concurrente | Pruebas de rendimiento con escenarios y percentiles |
| Sin estudio formal de usuarios | Usabilidad evaluada por diseño, no por observación | Pruebas con analistas y métricas de tarea |

# Conclusiones

El proyecto permitió diseñar y evaluar un prototipo integrado que reúne capacidades de detección de intrusiones, protección de telemetría IoT, análisis anti-phishing y auditoría web defensiva. La principal conclusión es que la integración no depende únicamente de conectar servicios: requiere un contrato semántico común, políticas explícitas, trazabilidad y una presentación honesta de los errores. El esquema `sicml.event.v1` y la separación entre análisis y publicación responden a esa necesidad dentro del alcance de laboratorio.

Scrum resultó apropiado para descomponer el trabajo en seis incrementos. La planificación parte de la infraestructura y la evidencia común, continúa con los módulos especializados y finaliza con la integración. Los diagramas UML y C4 no constituyen una fase aislada, sino artefactos vinculados a historias, componentes y pruebas. La metodología también obliga a diferenciar planificación reconstruida de evidencia histórica, evitando atribuir al proyecto mediciones de velocidad o reuniones no documentadas.

La arquitectura por capas y la hexagonal se demostraron complementarias. Las capas organizan presentación, adaptadores de entrada, aplicación, dominio e infraestructura; la hexagonal impone dependencias hacia el núcleo mediante puertos. El análisis del código muestra una separación útil en el orquestador de correo y en los contratos, pero también dependencias directas a frameworks y clientes que deben refactorizarse. Reconocer esta brecha es preferible a declarar una pureza arquitectónica inexistente.

Tabla: Conclusiones vinculadas a los objetivos específicos
| Objetivo | Resultado alcanzado | Conclusión y límite |
| --- | --- | --- |
| OE1 | Requisitos, historias, casos de uso y arquitectura trazada | Existe una base coherente para mantenimiento; faltan puertos compartidos |
| OE2 | Pipeline IDS con RF, SVM y MLP y evaluación oficial | El MLP logra F1 oficial 0,8108; no se justifica generalizar a producción |
| OE3 | Telemetría con AES-CCM, HMAC, nonce y frecuencia | Se demuestra el mecanismo; energía, persistencia y pruebas físicas quedan pendientes |
| OE4 | URL/correo con score, veredicto, extracción y resumen | Las 29 pruebas y muestras verifican el flujo; F1 sintético no es evidencia universal |
| OE5 | Evento común, web, historial y publicación por destinos | Se mejora la trazabilidad; la consistencia distribuida sigue siendo mejor esfuerzo |
| OE6 | Pruebas, análisis estático, métricas y limitaciones documentadas | La verificación es reproducible en phishing; cobertura IDS/IoT/E2E debe ampliarse |

Los resultados IDS confirman la importancia de evaluar fuera de la partición de entrenamiento. Las F1 internas próximas a uno disminuyen en KDDTest+, mientras que la precisión elevada convive con recall insuficiente. El sistema debe presentar esta información para impedir una falsa sensación de seguridad. La activación manual del MLP también evidencia la necesidad de registrar no solo métricas, sino decisiones de despliegue.

El análisis anti-phishing demuestra que señales heterogéneas pueden consolidarse de manera explicable. La autenticación declarada, el texto visible de los enlaces, la ofuscación y la clasificación de URLs aportan contextos distintos. No obstante, el veredicto es una ayuda para revisión humana, no una prueba concluyente de fraude. La falta de validación DKIM independiente y el uso de datos sintéticos limitan la generalización.

En síntesis, se alcanza el objetivo general en el nivel de un **prototipo académico funcional y evaluable**, no en el de una solución de producción. El sistema ofrece una base reproducible para futuras investigaciones centradas en datos modernos, medición física, endurecimiento y pruebas de escala.

# Recomendaciones

Las recomendaciones se ordenan por su efecto sobre la validez científica, la seguridad y la mantenibilidad. Las primeras acciones deben concentrarse en los límites que pueden cambiar una conclusión, antes de añadir nuevas funciones visuales.

- **Fortalecer los datos y la evaluación.** Incorporar CIC-IDS2017 u otro dataset moderno, capturas propias etiquetadas y una separación temporal de entrenamiento y prueba. Para phishing, utilizar fuentes autorizadas y deduplicar por dominio para reducir fuga de información.
- **Completar las pruebas pendientes.** Automatizar los escenarios IDS sin modelo, MQTT con HMAC inválido/replay/flooding, RBAC web, restauración y publicación con servicios caídos. Incorporar pruebas E2E y de carga con percentiles de latencia.
- **Cerrar la brecha hexagonal.** Extraer `ClassifyFlow`, `EventPublisher`, `AlertRepository` y `ScanRepository` como puertos. Componer adaptadores en el punto de arranque y validar todos los eventos contra el mismo JSON Schema antes de publicarlos.
- **Endurecer la seguridad.** Sustituir claves de laboratorio, habilitar TLS y autenticación en Elasticsearch/MQTT, incorporar MFA, limitar solicitudes por usuario y establecer políticas de retención, respaldo y protección de logs.
- **Medir el hardware real.** Ejecutar el firmware en ESP32, medir latencia extremo a extremo, memoria y consumo con INA219. Persistir nonces con expiración y estudiar el comportamiento tras reinicios o múltiples gateways.
- **Mejorar la autenticación de correo.** Verificar DKIM de forma independiente y analizar SPF/DMARC sobre una cadena de recepción confiable. Mantener la lectura de cabeceras como señal auxiliar, no como prueba única.
- **Formalizar el despliegue de modelos.** Registrar versión, dataset, fecha, criterio de selección, responsable y motivo de activación. La activación manual del MLP debe quedar vinculada a una decisión reproducible y a la posibilidad de rollback.
- **Evaluar con usuarios.** Realizar pruebas de tareas con analistas y visualizadores para medir comprensión del veredicto, tiempo de análisis y errores de interpretación, especialmente cuando la publicación queda degradada.

Estas acciones convierten las limitaciones identificadas en un backlog posterior priorizado. Cada una puede incorporarse como historia con criterios de aceptación, datos de prueba y evidencia, manteniendo el mismo enfoque iterativo utilizado en el proyecto.

# Bibliografía

Abu-Nimeh, S., Nappa, D., Wang, X., & Nair, S. (2007). A comparison of machine learning techniques for phishing detection. *Proceedings of the Anti-Phishing Working Groups 2nd Annual eCrime Researchers Summit*, 60–69.

Agencia de Gobierno Electrónico y Tecnologías de Información y Comunicación. (s. f.). *Modelo de Seguridad y Privacidad de la Información (MOSPI)*. https://www.agetic.gob.bo/

Al-Garadi, M. A., Mohamed, A., Al-Ali, A. K., Du, X., Ali, I., & Guizani, M. (2020). A survey of machine and deep learning methods for Internet of Things (IoT) security. *IEEE Communications Surveys & Tutorials, 22*(3), 1646–1685.

Buczak, A. L., & Guven, E. (2016). A survey of data mining and machine learning methods for cyber security intrusion detection. *IEEE Communications Surveys & Tutorials, 18*(2), 1153–1176.

Cockburn, A. (2005). *Hexagonal architecture*. https://alistair.cockburn.us/hexagonal-architecture/

Crocker, D., Hansen, T., & Kucherawy, M. (2011). *DomainKeys Identified Mail (DKIM) signatures* (RFC 6376). IETF. https://www.rfc-editor.org/rfc/rfc6376

Eisenbarth, T., Kumar, S., Paar, C., Poschmann, A., & Uhsadel, L. (2007). A survey of lightweight-cryptography implementations. *IEEE Design & Test of Computers, 24*(6), 522–533.

Estado Plurinacional de Bolivia. (2008). *Constitución Política del Estado*.

Estado Plurinacional de Bolivia. (2011). *Ley N.º 164 de 8 de agosto de 2011, Ley General de Telecomunicaciones, Tecnologías de Información y Comunicación*.

Estado Plurinacional de Bolivia. (2012). *Ley N.º 223 de 25 de mayo de 2012, Ley General de Firma Digital y Documento Electrónico*.

Fielding, R. T. (2000). *Architectural styles and the design of network-based software architectures* [Tesis doctoral, University of California, Irvine]. https://ics.uci.edu/~fielding/pubs/dissertation/top.htm

International Organization for Standardization. (2011). *ISO/IEC 25010:2011. Systems and software engineering — Systems and software Quality Requirements and Evaluation (SQuaRE) — System and software quality models*.

Kitterman, S. (2014). *Sender Policy Framework (SPF) for authorizing use of domains in email* (RFC 7208). IETF. https://www.rfc-editor.org/rfc/rfc7208

Krawczyk, H., Bellare, M., & Canetti, R. (1997). *HMAC: Keyed-hashing for message authentication* (RFC 2104). IETF. https://www.rfc-editor.org/rfc/rfc2104

Kucherawy, M., & Zwicky, E. (2015). *Domain-based Message Authentication, Reporting, and Conformance (DMARC)* (RFC 7489). IETF. https://www.rfc-editor.org/rfc/rfc7489

Martin, R. C. (2017). *Clean architecture: A craftsman’s guide to software structure and design*. Prentice Hall.

McGrew, D., & Viega, J. (2004). *The Galois/Counter Mode of operation (GCM)*. NIST.

Nir, Y., & Langley, A. (2018). *ChaCha20 and Poly1305 for IETF protocols* (RFC 8439). IETF. https://www.rfc-editor.org/rfc/rfc8439

OWASP Foundation. (2021). *OWASP Top 10:2021*. https://owasp.org/Top10/

Sahingoz, O. K., Buber, E., Demir, O., & Diri, B. (2019). Machine learning based phishing detection from URLs. *Expert Systems with Applications, 117*, 345–357.

Scarfone, K., & Mell, P. (2007). *Guide to intrusion detection and prevention systems (IDPS)* (NIST SP 800-94). National Institute of Standards and Technology. https://csrc.nist.gov/pubs/sp/800/94/final

Schwaber, K., & Sutherland, J. (2020). *The Scrum Guide*. https://scrumguides.org/scrum-guide.html

Shone, N., Ngoc, T. N., Phai, V. D., & Shi, Q. (2018). A deep learning approach to network intrusion detection. *IEEE Transactions on Emerging Topics in Computational Intelligence, 2*(1), 41–50.

Sommer, R., & Paxson, V. (2010). Outside the closed world: On using machine learning for network intrusion detection. *IEEE Symposium on Security and Privacy*, 305–316.

Tavallaee, M., Bagheri, E., Lu, W., & Ghorbani, A. A. (2009). A detailed analysis of the KDD CUP 99 data set. *IEEE Symposium on Computational Intelligence for Security and Defense Applications*.

Vinayakumar, R., Alazab, M., Soman, K. P., Poornachandran, P., Al-Nemrat, A., & Venkatraman, S. (2019). Deep learning approach for intelligent intrusion detection system. *IEEE Access, 7*, 41525–41550.

# Anexos

## Anexo A. Ejemplo de Uso del Endpoint de Correo

El endpoint acepta un archivo mediante multipart o su contenido en base64. Los comandos siguientes utilizan exclusivamente las muestras del repositorio y no requieren publicar en servicios reales cuando las variables de eventos están desactivadas.

```bash
uvicorn api:app --app-dir phishing --port 8089

curl -F "file=@phishing/tests/samples/phish_paypal.eml" \
  "http://127.0.0.1:8089/analyze-email?publish=false"

curl -H "Content-Type: application/json" \
  -d "{\"eml_base64\": \"$(base64 -w0 phishing/tests/samples/legit_newsletter.eml)\"}" \
  "http://127.0.0.1:8089/analyze-email?publish=false"
```

Tabla: Estructura resumida de la respuesta `/analyze-email`
| Campo | Contenido |
| --- | --- |
| `request_id`, `analyzed_at`, `duration_ms` | Trazabilidad de la solicitud |
| `email` | Remitente, reply-to, asunto, message-id, fecha y tamaño |
| `authentication` | SPF, DKIM, DMARC, dominios e incidencias |
| `urls` | URL, score, veredicto, origen, fuente y señales |
| `url_stats` | Totales por veredicto e indicador de truncamiento |
| `url_max_score`, `auth_risk`, `score`, `verdict` | Consolidación cuantitativa |
| `summary`, `reasons` | Resumen ejecutivo y motivos |
| `event` | Evento, publicación y estado de Elasticsearch/PostgreSQL |

## Anexo B. Ejemplo de Evento Normalizado

```json
{
  "schema": "sicml.event.v1",
  "@timestamp": "2026-11-20T12:00:00+00:00",
  "module": "phishing",
  "event_type": "email_analysis",
  "attack_type": "phish_email",
  "severity": "critica",
  "score": 1.0,
  "source": "email_analysis",
  "raw": {
    "summary": "Veredicto PHISHING (score 1.00)",
    "dangerous_urls": [
      {"url": "https://paypal.com.secure-update.net/login?id=77", "score": 1.0, "verdict": "phish"}
    ],
    "auth_failures": ["spf", "dmarc"]
  },
  "payload": {
    "request_id": "142f9790d932431391dbc46617e6fac2",
    "verdict": "phish",
    "subject": "Su cuenta ha sido limitada"
  }
}
```

El ejemplo es ilustrativo y utiliza la muestra sintética del proyecto. No constituye evidencia de un correo real interceptado ni contiene credenciales válidas.

## Anexo C. Reproducibilidad Técnica

Tabla: Comandos de reproducción por módulo
| Módulo | Secuencia principal |
| --- | --- |
| IDS datos | `python ids/ml/download_nsl_kdd.py`; `python ids/ml/preprocess.py` |
| IDS modelos | `python ids/ml/train_models.py`; `python ids/ml/evaluate_official.py` |
| IDS servicio | `uvicorn ids.inference.service:app --port 8088` |
| Phishing modelo | `python phishing/train.py` |
| Phishing servicio | `uvicorn api:app --app-dir phishing --port 8089` |
| Phishing pruebas | `python -m pytest phishing/tests -q` |
| Web | `cd sic-ml-web`; `npm install`; `npm run dev` |
| Web calidad | `npx tsc --noEmit`; `npx eslint` |
| Observabilidad | `cd ids`; `docker compose up -d` |
| IoT | `docker compose -f iot/broker/docker-compose.yml up -d`; `python iot/gateway/gateway.py` |
| Auditoría | `python web-audit/scanner.py --url http://localhost:3000 --out docs/evidencia/auditoria.json` |

Las rutas de PostgreSQL, servicios y claves se configuran en archivos de entorno locales. No se incluyen contraseñas reales en el documento. Los scripts SQL deben aplicarse en el orden numérico indicado por `sic-ml-web/README.md` y la guía de despliegue.

## Anexo D. Evidencias del Repositorio

Tabla: Ubicación de las evidencias citadas
| Evidencia | Ruta |
| --- | --- |
| Esquema de evento | `dashboard/schemas/evento.schema.json` |
| Métricas internas IDS | `ids/ml/artifacts/metrics.json` |
| Métricas oficiales IDS | `ids/ml/artifacts/official_test_metrics.json` |
| Manifiesto activo | `ids/ml/artifacts/model_manifest.json` |
| Evidencia MLP | `docs/evidencia/nsl-kdd-red-neuronal/` |
| Métricas phishing | `phishing/models/metrics.json` |
| Correos de prueba | `phishing/tests/samples/` |
| Pruebas anti-phishing | `phishing/tests/` |
| Benchmark IoT | `iot/benchmarks/overhead.json` |
| Esquema relacional | `sic-ml-web/postgres-local/001_sic_ml_local.sql` |
| Historial de correos | `sic-ml-web/postgres-local/008_phishing_email.sql` |
| Guía de arranque | `docs/LEVANTAR.md` |
| Estado del arte | `docs/estado-del-arte.md` |
| Definition of Done | `docs/definition-of-done.md` |

## Anexo E. Glosario

Tabla: Glosario técnico del proyecto
| Término | Definición utilizada en el documento |
| --- | --- |
| Adaptador | Componente que traduce un protocolo o tecnología hacia un caso de uso o puerto |
| AEAD | Cifrado autenticado con datos asociados; protege confidencialidad e integridad |
| Blocklist | Lista de dominios conocidos como maliciosos que fuerza veredicto phish al coincidir |
| DTO | Objeto de transferencia de datos entre adaptadores y casos de uso |
| EVE JSON | Formato de eventos producido por Suricata |
| F1 | Media armónica entre precisión y recall; en IDS se reporta para la clase ataque |
| Hexagonal | Arquitectura que aísla el núcleo mediante puertos y adaptadores |
| HMAC | Código de autenticación de mensaje basado en hash y clave compartida |
| Incremento | Suma de trabajo completado que cumple la Definition of Done |
| Mejor esfuerzo | Publicación que informa fallos sin invalidar el análisis principal |
| MLP | Perceptrón multicapa utilizado como modelo neuronal del pipeline IDS |
| Nonce | Número utilizado una sola vez para cifrado y detección de repetición |
| Puerto | Contrato definido por el núcleo para obtener una capacidad externa |
| RBAC | Control de acceso basado en roles admin, analista y viewer |
| Recall | Proporción de positivos reales correctamente detectados |
| Score | Puntuación numérica de riesgo; no equivale a certeza o probabilidad judicial |
| Soft delete | Borrado lógico mediante `deleted_at` e `is_active`, reversible por restauración |
| Sprint | Ventana fija de trabajo que produce un incremento demostrable |
