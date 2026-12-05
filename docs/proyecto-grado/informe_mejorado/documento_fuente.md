# Capítulo 1

## 1. Introducción

La digitalización de los procesos administrativos y productivos aumenta la cantidad de eventos de seguridad que una organización debe revisar. Los registros de red, las cuentas de usuario y las alertas suelen distribuirse entre herramientas que no comparten un formato común. Esta dispersión dificulta priorizar incidentes, conservar evidencias y conocer quién realizó cada acción. El problema se vuelve especialmente relevante cuando no existe un equipo especializado de seguridad y el análisis depende de revisiones manuales.

El presente proyecto propone **SIC-ML**, un prototipo académico de ciberseguridad para el caso de estudio denominado DESMART LTDA. El compromiso mínimo comprende un módulo administrativo para gestionar usuarios, roles, alertas y reportes, y un módulo de detección de intrusiones basado en Machine Learning. Suricata aporta eventos EVE JSON; un servicio de inferencia clasifica el tráfico; y la aplicación web concentra la consulta, el seguimiento y la generación de reportes. La evaluación se realizará en un laboratorio controlado, sin afirmar que los resultados puedan trasladarse directamente a una red de producción.

La protección de dispositivos IoT, el análisis anti-phishing y la auditoría web se mantienen como líneas de ampliación. No forman parte de los entregables obligatorios ni de la pregunta central, porque desarrollar simultáneamente todos esos componentes excedería el tiempo disponible para una sola persona. Esta decisión permite conservar los objetivos medibles ya planteados —F1 de ataque igual o superior a 0,90 como meta experimental y latencia de inferencia inferior a cinco segundos— y añadir criterios de calidad, seguridad y trazabilidad del software.

![Arquitectura general del compromiso mínimo](figuras/fig01_arquitectura_general.png)

### 1.1. Presentación del problema de investigación

En un escenario de monitoreo no integrado, Suricata genera registros, el modelo de aprendizaje automático entrega una predicción y el analista debe trasladar manualmente ese resultado a una hoja de cálculo o a otro sistema. El proceso dificulta relacionar el evento original con la alerta, asignar su seguimiento y elaborar un reporte consolidado. Además, si los usuarios comparten privilegios excesivos o no existe auditoría, no puede garantizarse la trazabilidad de las acciones administrativas.

SIC-ML delimita el problema a tres necesidades observables: normalizar eventos de red, clasificarlos con un modelo evaluado mediante métricas reproducibles y gestionar el ciclo de vida de las alertas con control de acceso basado en roles. La solución no ejecuta acciones ofensivas ni de contención automática. Su propósito es apoyar la revisión humana y producir evidencia técnica sobre la viabilidad del prototipo.

### 1.2. Antecedentes

#### 1.2.1. Antecedentes de la institución

**DESMART LTDA. es la denominación adoptada para un caso académico.** En la documentación disponible no constan una razón social verificada, el giro comercial, el número de trabajadores, el inventario de equipos ni incidentes históricos atribuibles a esa denominación. Por consiguiente, este informe no presenta cifras, pérdidas o vulnerabilidades como hechos empresariales. Esta delimitación evita sustituir la investigación de campo por supuestos.

El caso representa una organización que necesita ordenar usuarios, roles, eventos de red, alertas y reportes. La caracterización efectiva se obtendrá mediante una entrevista al encargado de tecnologías de información —o al rol equivalente—, una encuesta al personal incluido en el estudio y una revisión documental autorizada. Los instrumentos se encuentran en los anexos A y B. Hasta su aplicación, no se afirma que la organización haya sufrido un incidente concreto ni que carezca de controles específicos.

La Universidad Privada “Franz Tamayo”, la Facultad de Ingeniería y la Carrera de Ingeniería en Sistemas constituyen el marco formativo del proyecto. La institución académica aporta el escenario de revisión y validación metodológica; no se le atribuye el encargo comercial del sistema. Antes de una eventual implantación deberá validarse la existencia y el contexto real de la organización, obtener autorización y completar el diagnóstico institucional.

#### 1.2.2. Antecedentes del problema de investigación

Los sistemas de detección de intrusiones pueden emplear firmas, análisis de anomalías o una combinación de ambos enfoques. Scarfone y Mell (2007) describen sus funciones y límites operativos. Los métodos basados en aprendizaje automático amplían la capacidad de clasificación, pero Buczak y Guven (2016) señalan la necesidad de seleccionar adecuadamente atributos, algoritmos y métricas. Sommer y Paxson (2010) advierten, además, que un resultado elevado en un dataset no demuestra por sí solo utilidad en una red real.

NSL-KDD se utiliza como conjunto inicial porque reduce registros redundantes de KDD Cup 99 y permite una comparación reproducible (Tavallaee et al., 2009). Su antigüedad y sus diferencias respecto del tráfico actual constituyen una limitación. Por ello, la evaluación distinguirá entrenamiento, validación y prueba; reportará métricas por clase y matriz de confusión; y evitará interpretar accuracy como único criterio de selección. CIC-IDS2017 se reserva como validación complementaria si los recursos de tiempo y cómputo lo permiten (Sharafaldin et al., 2018).

#### 1.2.3. Antecedentes del proyecto de investigación

La revisión reúne trabajos de 2022 a 2026 en el ámbito regional y de 2024 a 2026 en el internacional, además de las fuentes fundamentales citadas en el marco teórico. Las investigaciones de IoT y phishing se conservan como antecedentes de las ampliaciones propuestas, no como funcionalidades del compromiso mínimo.

##### 1.2.3.1. Antecedentes regionales de América Latina

Tabla: Antecedentes regionales de América Latina
| Autor y año | Enfoque | Aporte para SIC-ML | Limitación reconocida |
| --- | --- | --- | --- |
| Almaraz-Rivera et al. (2022) | Dataset LATAM-DDoS-IoT y clasificación de tráfico | Evidencia el valor de datos regionales y de métricas comparables | Su contexto IoT no equivale a la red del caso académico |
| Carrizo Garcia y Álvarez Galarza (2024) | Software libre, Snort, Random Forest y CIC-IDS2017 | Respalda el uso de herramientas abiertas y evaluación de DDoS | Los resultados reportados no deben generalizarse a otros datasets |
| Calderon Ari y Naira Chinchay (2025) | IDS supervisado para redes del sector industrial | Orienta el reporte de accuracy, precisión, recall y F1 | El entorno industrial difiere del laboratorio propuesto |
| Sánchez Mojica, Barrientos Monsalve y Cordero Díaz (2025) | XGBoost con características de red y prácticas de usuarios | Relaciona comportamiento, red y detección de intrusiones | Requiere validación independiente y no sustituye datos locales |
| Celi Sandoya (2023) | Revisión de soluciones de ciberseguridad para redes IoT en América Latina | Aporta contexto regional para una ampliación futura | No evalúa el módulo administrativo ni el IDS del alcance mínimo |

##### 1.2.3.2. Antecedentes internacionales

Tabla: Antecedentes internacionales
| Autor y año | Enfoque | Aporte para SIC-ML | Limitación reconocida |
| --- | --- | --- | --- |
| Alromaihi, Rouached y Akremi (2025) | Arquitectura IDS con ML y evaluación sobre datasets CIC | Sirve de referencia para comparar desempeño y tiempo de detección | La arquitectura y los datos difieren del presente prototipo |
| Chelloug (2024) | Clasificación multiclase de intrusiones mediante stacking profundo | Fundamenta comparar modelos y analizar F1 además de accuracy | El alcance mínimo usa clasificación binaria, no stacking obligatorio |
| Amirkhanova et al. (2026) | Cifrado AES-GCM de extremo a extremo con ESP32, MQTT y Raspberry Pi | Aporta mediciones para una futura ampliación IoT | No corresponde a un entregable del compromiso mínimo |
| Angelina y Marcus (2026) | Comparación de AES-GCM y ChaCha20-Poly1305 en ESP32 | Orienta criterios de costo computacional para IoT | Requiere hardware y experimentos fuera del alcance actual |
| Ghalechyan et al. (2024) | Detección de URLs de phishing con redes neuronales | Constituye antecedente para una futura extensión anti-phishing | No demuestra resultados en correos o URLs de DESMART |

El vacío abordado no es la ausencia de modelos de detección, sino la necesidad de vincular un IDS evaluado con administración de usuarios, roles, alertas, auditoría y reportes bajo un alcance realizable. SIC-ML adopta las métricas y precauciones de estos trabajos sin afirmar superioridad sobre ellos.

### 1.3. Argumentación de la importancia del objeto de estudio

El estudio es pertinente porque aborda un problema de ingeniería verificable: transformar registros heterogéneos en alertas gestionables sin perder la relación con el evento original. La integración de inferencia y administración permite evaluar tanto el desempeño predictivo como la utilidad funcional del prototipo. Un modelo con una métrica elevada, pero sin control de acceso, trazabilidad o presentación comprensible, no resolvería el problema completo del caso.

La delimitación también es metodológicamente relevante. En lugar de distribuir seis meses entre tres sistemas independientes, el proyecto concentra el esfuerzo en un recorrido extremo a extremo: evento EVE JSON, normalización, predicción, alerta, revisión y reporte. Las extensiones solo podrán iniciarse cuando ese recorrido haya superado sus criterios de aceptación.

### 1.4. Novedad científica

La contribución se plantea como una **novedad tecnológica contextual y experimental**, no como la creación de un nuevo algoritmo. Comprende: un contrato de evento que conserva el vínculo entre captura, predicción y alerta; una comparación reproducible de Random Forest, SVM y MLP; y una evaluación conjunta de métricas de ML, latencia y características de calidad del software.

La investigación aportará una arquitectura y un protocolo de evaluación documentados, con resultados positivos o negativos expresados sin sesgo de confirmación. La meta F1 ≥ 0,90 es un criterio de aceptación previo, no un resultado anticipado. Si no se alcanza, se analizarán las causas y se reportarán las métricas efectivamente obtenidas.

### 1.5. Marco teórico

#### 1.5.1. Sistemas de detección de intrusiones

Un IDS basado en firmas reconoce patrones previamente definidos; uno basado en anomalías estima desviaciones respecto de una referencia. SIC-ML utiliza Suricata para capturar y estructurar eventos y un clasificador supervisado para apoyar su interpretación. La salida del modelo no sustituye la validación del analista, porque los falsos positivos pueden generar trabajo innecesario y los falsos negativos pueden ocultar amenazas (Scarfone & Mell, 2007).

El laboratorio se limita a datos públicos, tráfico sintético y capturas propias autorizadas. No se realizarán escaneos contra terceros, explotación de vulnerabilidades ni respuesta automática sobre activos productivos.

#### 1.5.2. Aprendizaje automático y métricas de evaluación

Random Forest ofrece una referencia robusta y permite analizar la importancia de atributos; SVM proporciona un clasificador de frontera distinta; y el perceptrón multicapa (MLP) representa una alternativa neuronal. La comparación empleará el mismo preprocesamiento, las mismas particiones y un registro de hiperparámetros para evitar diferencias atribuibles al procedimiento.

En clasificación binaria, TP representa ataques correctamente detectados; TN, tráfico normal correctamente identificado; FP, tráfico normal marcado como ataque; y FN, ataques clasificados como normales. Las métricas se definen como:

```
Precisión = TP / (TP + FP)
Recall = TP / (TP + FN)
F1 = 2 × Precisión × Recall / (Precisión + Recall)
FPR = FP / (FP + TN)
Accuracy = (TP + TN) / (TP + TN + FP + FN)
```

La selección priorizará F1 de la clase ataque y recall, sin omitir precisión, FPR, matriz de confusión ni latencia. La meta experimental será F1 ≥ 0,90 y el tiempo de inferencia por evento deberá ser menor que cinco segundos en el equipo documentado. Se informarán media, mediana y percentil 95 de latencia, junto con el tamaño de la muestra.

#### 1.5.3. Datasets y reproducibilidad

El preprocesamiento incluirá limpieza, conversión de tipos, codificación one-hot y escalado. Los transformadores se ajustarán únicamente con entrenamiento y después se aplicarán a validación y prueba para evitar fuga de información. La división estratificada de referencia será 70 % para entrenamiento, 15 % para validación y 15 % para prueba interna; el archivo oficial KDDTest+ se evaluará por separado cuando corresponda.

Cada ejecución registrará versión del dataset, semilla, atributos, hiperparámetros, biblioteca, artefacto del modelo y métricas. Esta trazabilidad permite repetir el experimento y explicar diferencias. NSL-KDD constituye una referencia académica, no una representación completa de amenazas contemporáneas (Tavallaee et al., 2009; Sommer & Paxson, 2010).

#### 1.5.4. Arquitectura de software

La arquitectura por capas separa presentación, aplicación, dominio e infraestructura. La presentación gestiona interacción y validación básica; la aplicación coordina casos de uso y transacciones; el dominio contiene entidades y reglas; y la infraestructura implementa persistencia, autenticación, captura e inferencia. Las dependencias se dirigen hacia el núcleo para reducir el acoplamiento con frameworks.

![Paquetes generales por capas](figuras/fig02_paquetes_general.png)

Los puertos y adaptadores complementan esta separación: un puerto define la operación que el núcleo necesita y un adaptador la implementa con PostgreSQL, Elasticsearch, Suricata o el servicio ML. De este modo, una prueba puede sustituir un servicio externo por una implementación controlada sin alterar las reglas de negocio.

![Paquetes del módulo IDS con Machine Learning](figuras/fig03_paquetes_ids.png)

![Paquetes del módulo administrativo](figuras/fig04_paquetes_admin.png)

#### 1.5.5. Administración, control de acceso y auditoría

El control de acceso basado en roles (RBAC) asigna permisos según responsabilidades. El rol administrador gestiona usuarios y roles; el analista consulta eventos, gestiona alertas y genera reportes; y el servicio IDS dispone únicamente de permisos de integración. Las credenciales no se almacenarán en texto plano, las sesiones tendrán vencimiento y toda operación administrativa registrará usuario, fecha, entidad y resultado.

La baja lógica utilizará `deleted_at` e `is_active` cuando corresponda. Este mecanismo preserva la trazabilidad, pero no equivale a conservar datos indefinidamente: la retención deberá tener plazo, finalidad y un procedimiento autorizado de eliminación física.

#### 1.5.6. Scrum como marco de desarrollo

Scrum organiza el trabajo en incrementos mediante un Product Backlog, Sprint Backlog e incremento verificable. Schwaber y Sutherland (2020) definen compromisos y eventos que se adaptarán al carácter unipersonal del proyecto, asumido por **Adalit Ticona Torrez**. El docente revisará los incrementos sin que ello implique trasladarle formalmente un rol de equipo.

Cada sprint de dos semanas incluirá planificación, seguimiento breve, revisión y retrospectiva. Diseño, implementación, pruebas y documentación ocurrirán dentro de cada sprint; no se plantearán fases secuenciales de cascada. La definición de terminado exigirá código versionado, pruebas, evidencia funcional y documentación actualizada.

#### 1.5.7. Calidad y pruebas con ISO/IEC 25010

ISO/IEC 25010:2023 orienta la evaluación de la calidad del producto software. Para el prototipo se considerarán idoneidad funcional, eficiencia de desempeño, usabilidad, fiabilidad, seguridad, mantenibilidad y portabilidad, según su pertinencia. La norma sirve como marco de características; no implica que el prototipo obtenga una certificación.

Las pruebas unitarias verificarán reglas y transformaciones; las de API, autenticación, permisos y validación; las de integración, el recorrido EVE JSON → inferencia → alerta; y las de aceptación, las tareas del administrador y del analista. Los defectos críticos deberán resolverse antes de la aceptación y los resultados se registrarán como superados, fallidos o bloqueados.

#### 1.5.8. Estimación de costos y evaluación financiera

COCOMO II estima esfuerzo a partir del tamaño, factores de escala y multiplicadores de esfuerzo. En su forma de post-arquitectura, `PM = A × KLOC^E × ΠEM`, donde PM representa personas-mes y `E = B + 0,01 × ΣSF`. La duración se estima con `TDEV = C × PM^F`. Boehm et al. (2000) advierten que estas ecuaciones deben calibrarse y no sustituyen el seguimiento real.

El Valor Actual Neto descuenta los flujos futuros: `VAN = −I₀ + Σ[FCₜ / (1 + r)^t]`. La Tasa Interna de Retorno es la tasa que hace VAN = 0. En este proyecto ambos indicadores se calcularán únicamente como un escenario financiero explícito, porque no existen ingresos, ahorros ni costos operativos verificados de DESMART.

#### 1.5.9. Herramientas y tecnologías de soporte

- Captura y normalización: Suricata, salida EVE JSON y Python.
- Machine Learning: scikit-learn, pandas, NumPy y joblib; MLP implementado con la biblioteca disponible y documentada.
- Aplicación: Next.js + React + API, con validación de entradas y RBAC.
- Persistencia: PostgreSQL para usuarios, alertas, auditoría y reportes; Elasticsearch + Kibana + Filebeat para observabilidad.
- Control y pruebas: Git + GitHub, pytest y pruebas de integración en el laboratorio.

La selección evita depender de servicios de pago. Las versiones y parámetros de despliegue se consignarán en la guía técnica para que las pruebas sean reproducibles.

# Capítulo 2. Justificación del proyecto

## 2.1. Justificación académica

El proyecto integra conocimientos de redes, inteligencia artificial, bases de datos, ingeniería de software y seguridad de la información. Su evaluación exige relacionar una pregunta de investigación con requisitos, arquitectura, instrumentos, métricas y evidencias. La reducción del alcance fortalece esta coherencia porque cada objetivo puede vincularse con un entregable y una prueba concreta.

## 2.2. Justificación técnica

Las tecnologías seleccionadas son documentadas y permiten construir incrementos pequeños. Suricata puede generar eventos sin desarrollar un capturador desde cero; scikit-learn facilita comparaciones reproducibles; PostgreSQL soporta restricciones y transacciones; y Next.js concentra la interfaz y las rutas de aplicación. La arquitectura por capas y los puertos/adaptadores permiten probar el núcleo sin depender siempre de servicios externos.

La viabilidad se condiciona al laboratorio y al compromiso mínimo. No se promete alta disponibilidad, detección universal de amenazas ni funcionamiento con volumen productivo. Estos aspectos requerirían otra infraestructura, datos representativos y pruebas adicionales.

## 2.3. Justificación económica

El aprovechamiento de software abierto y de un equipo existente reduce la inversión directa. El costo principal será el tiempo de análisis, desarrollo y evaluación. El capítulo metodológico presenta una estimación COCOMO II y un escenario VAN/TIR con supuestos explícitos, evitando atribuir ahorros reales a una empresa cuyos datos financieros no están disponibles.

## 2.4. Justificación práctica y social

El prototipo puede apoyar la formación en análisis de alertas, revisión de modelos y administración segura. La presentación de probabilidades y métricas junto con el evento original favorece una interpretación responsable: una puntuación no es una sentencia y la decisión final requiere contexto. Asimismo, el repositorio y la documentación pueden servir como referencia para otros proyectos académicos.

El diseño restringe las pruebas a recursos propios y evita exponer datos de terceros. Esta delimitación aporta una práctica de seguridad defensiva compatible con la privacidad y con la supervisión humana.

## 2.5. Justificación legal y ética

La Constitución Política del Estado, en su artículo 21, reconoce la intimidad personal y familiar y el derecho a conocer, acceder, rectificar y oponerse al tratamiento de datos personales en archivos públicos o privados. Su artículo 130 prevé la Acción de Protección de Privacidad frente al registro indebido o ilegal de datos en archivos o bancos de datos públicos o privados. Por ello, la aplicación deberá minimizar datos, informar su finalidad, limitar permisos y facilitar corrección o eliminación cuando corresponda (Estado Plurinacional de Bolivia, 2009).

La Ley General de Telecomunicaciones, Tecnologías de Información y Comunicación N.º 164 reconoce derechos de privacidad y protección de datos personales de usuarias y usuarios, y establece obligaciones para operadores y proveedores dentro de su ámbito. Sus artículos 73 y 74 se tomarán como referencia cuando el caso involucre servicios regulados por esa ley; no se presumirá que toda empresa actúa como operador de telecomunicaciones (Estado Plurinacional de Bolivia, 2011).

Antes de recolectar información se solicitará consentimiento informado y autorización institucional. Las entrevistas y encuestas se anonimizarán en el informe; los registros de red se depurarán o seudonimizarán; y los archivos se almacenarán con acceso restringido. La vigencia y aplicabilidad sectorial de las normas deberá revisarse antes de una implantación real, ya que este documento no constituye asesoría legal.

# Capítulo 3. Diseño teórico de la investigación

## 3.1. Problemática

### 3.1.1. Nivel macro: contexto mundial

Las organizaciones dependen de servicios conectados y reciben volúmenes crecientes de registros de seguridad. Los IDS basados únicamente en firmas requieren actualización constante, mientras que los modelos de aprendizaje automático pueden clasificar comportamientos no representados por una regla concreta. Sin embargo, la literatura advierte diferencias entre el rendimiento en datasets y el desempeño en entornos reales, además de problemas de falsos positivos, deriva de datos y escasa explicabilidad (Sommer & Paxson, 2010; Buczak & Guven, 2016).

A esta dificultad técnica se suma la fragmentación operativa. Una predicción aislada no asigna responsables, no documenta el estado de atención y tampoco produce por sí misma un reporte auditable. El desafío mundial no consiste solo en mejorar clasificadores, sino en integrarlos en procesos comprensibles, medibles y supervisados.

### 3.1.2. Nivel meso: contexto boliviano

En Bolivia, la adopción de servicios digitales convive con recursos heterogéneos para monitoreo y protección. Las organizaciones pueden depender de herramientas separadas y de personal que asume varias funciones, por lo que una solución experimental debe considerar costo, facilidad de despliegue y aprendizaje. La Constitución Política del Estado y la Ley N.º 164 también exigen prestar atención a privacidad y datos personales cuando se procesan registros asociados a personas o comunicaciones.

Los antecedentes regionales muestran avances en datasets, algoritmos y software abierto, pero sus resultados no pueden trasladarse automáticamente al caso. Se requiere una evaluación local, autorizada y limitada a datos de laboratorio, junto con mecanismos de administración que permitan documentar las decisiones.

### 3.1.3. Nivel micro: caso académico DESMART LTDA.

En el caso académico de DESMART LTDA. no se dispone de un inventario validado de activos, cantidad de usuarios, actividad comercial ni registro histórico de incidentes. Esta ausencia de información verificada impide cuantificar pérdidas o afirmar vulnerabilidades específicas. La situación de partida es, por tanto, una necesidad de diagnóstico y no la confirmación de incidentes empresariales.

Para el prototipo se plantea un escenario de laboratorio en el que los eventos de red y las alertas deben consultarse desde una aplicación con roles y auditoría. La entrevista y la encuesta permitirán determinar si ese escenario corresponde a necesidades reales, qué actores participan y qué datos pueden tratarse legítimamente. Mientras ese diagnóstico no se realice, las conclusiones se limitarán al artefacto y a sus experimentos controlados.

## 3.2. Formulación del problema

**¿Cómo diseñar y evaluar un prototipo SIC-ML para el caso académico DESMART LTDA. que integre la administración de usuarios, roles, alertas y reportes con la detección de anomalías de red mediante Machine Learning, cumpliendo criterios de desempeño, calidad y protección de datos en un entorno controlado de La Paz durante seis meses?**

La pregunta se desagrega en cinco ejes: requisitos y trazabilidad; desempeño predictivo; latencia e interoperabilidad; administración segura; y calidad verificable. Cada eje se relaciona con un objetivo y una evidencia en la matriz de consistencia. No se repite la formulación en otros apartados.

## 3.3. Objetivos

### 3.3.1. Objetivo general

Diseñar y evaluar un prototipo SIC-ML para el caso académico DESMART LTDA. que integre la gestión de usuarios, roles, alertas y reportes con la detección de anomalías de red mediante Machine Learning, utilizando métricas de desempeño, pruebas ISO/IEC 25010 y criterios de protección de datos en un entorno controlado.

### 3.3.2. Objetivos específicos

1. Diagnosticar los requisitos del caso mediante revisión documental, una entrevista al encargado de TI o rol equivalente y una encuesta al personal seleccionado, y traducirlos a historias de usuario, criterios de aceptación y una arquitectura por capas con puertos y adaptadores.
2. Implementar el módulo administrativo con autenticación, RBAC, gestión de usuarios y roles, consulta y cambio de estado de alertas, baja lógica, auditoría y generación de reportes filtrados.
3. Entrenar y comparar Random Forest, SVM y MLP sobre NSL-KDD con particiones y preprocesamiento reproducibles, procurando una meta de F1 de ataque ≥ 0,90 y reportando accuracy, precisión, recall, FPR y matriz de confusión sin ocultar resultados desfavorables.
4. Integrar Suricata, normalización EVE JSON, inferencia y persistencia de alertas, midiendo el tiempo de procesamiento por evento con meta de latencia < 5 s y documentando los errores y las condiciones de prueba.
5. Evaluar el prototipo mediante pruebas unitarias, de API, integración y aceptación basadas en ISO/IEC 25010:2023, además de una estimación COCOMO II y un análisis financiero de escenario, documentando limitaciones y ampliaciones futuras.

## 3.4. Delimitaciones

### 3.4.1. Delimitación de contenido

El contenido comprende clasificación binaria `normal`/`attack`, administración de usuarios y roles, gestión de alertas, auditoría, reportes y pruebas del flujo integrado. NSL-KDD será el dataset principal; CIC-IDS2017 será complementario y condicionado a recursos. IoT, anti-phishing y auditoría web se describen únicamente como ampliaciones.

### 3.4.2. Delimitación temporal

La planificación comprende seis meses y doce sprints de dos semanas. La estimación es preliminar y se revisará en cada sprint. Las extensiones no consumirán tiempo del compromiso mínimo: requerirán una nueva priorización después de su aceptación.

### 3.4.3. Delimitación espacial

El desarrollo y las pruebas se realizarán en La Paz, Bolivia, en una estación de trabajo y servicios locales o contenedores. Solo se utilizarán datasets públicos, tráfico sintético y capturas de una red propia autorizada. No se analizarán redes públicas, sistemas de terceros ni información productiva sin autorización.

## 3.5. Alcance y limitaciones

Tabla: Alcance incluido y exclusiones del compromiso mínimo
| Incluido | Excluido o condicionado |
| --- | --- |
| Usuarios, roles, sesiones y permisos RBAC | Administración de una empresa real sin diagnóstico y autorización |
| Consulta, asignación, estado y baja lógica de alertas | Respuesta automática, bloqueo o contención de incidentes |
| Reportes por periodo, severidad y estado | Business intelligence avanzado o reportes regulatorios certificados |
| Suricata + normalización + inferencia + persistencia | Instalación en una red de producción |
| Comparación RF, SVM y MLP con NSL-KDD | Garantía de detección de ataques desconocidos o ausencia de falsos positivos |
| Pruebas de laboratorio y documentación | Certificación ISO, pruebas de intrusión o evaluación de terceros |
| IoT, anti-phishing y auditoría web como futuras líneas | Estos módulos no son entregables del período planificado |

Las principales limitaciones son la antigüedad de NSL-KDD, la falta de datos institucionales verificados, la ejecución unipersonal y la imposibilidad de generalizar resultados de laboratorio. La meta F1 no se convertirá en una afirmación de eficacia si no es respaldada por el experimento.

## 3.6. Operacionalización de variables

Tabla: Operacionalización de variables e indicadores
| Variable | Dimensión | Indicador | Instrumento o fuente |
| --- | --- | --- | --- |
| Desempeño predictivo | Corrección de la clasificación | F1, precisión, recall, accuracy, FPR y matriz de confusión | Protocolo ML y archivos de métricas |
| Eficiencia | Tiempo de procesamiento | Media, mediana y p95 de latencia por evento; meta < 5 s | Registro de inferencia con marca temporal |
| Interoperabilidad | Integración del flujo | Eventos válidos que producen una alerta trazable | Prueba E2E y contrato JSON |
| Seguridad de la aplicación | Control de acceso y trazabilidad | Accesos no autorizados bloqueados y acciones auditadas | Pruebas RBAC y tabla de auditoría |
| Calidad del producto | Idoneidad, fiabilidad, usabilidad y mantenibilidad | Casos superados, defectos y tareas completadas | Matriz de pruebas ISO/IEC 25010 |
| Viabilidad | Esfuerzo y escenario financiero | PM, TDEV, costo estimado, VAN y TIR | COCOMO II y supuestos documentados |

## 3.7. Matriz de consistencia

Tabla: Matriz de consistencia entre objetivos y evidencias
| Objetivo específico | Entregable | Indicador de aceptación | Evidencia |
| --- | --- | --- | --- |
| OE1: diagnóstico y arquitectura | Requisitos, backlog y diagramas | Requisitos trazados a historias y pruebas | Matriz de requisitos y actas autorizadas |
| OE2: módulo administrativo | Aplicación web con RBAC y auditoría | Flujos críticos superados y permisos verificados | Pruebas funcionales y registros |
| OE3: comparación de modelos | Modelos y reporte de métricas | Meta F1 ≥ 0,90 o análisis justificado del incumplimiento | Artefactos, semillas y matrices de confusión |
| OE4: integración IDS | Flujo EVE JSON → alerta | Latencia < 5 s y trazabilidad del evento | Logs, prueba E2E y mediciones |
| OE5: evaluación integral | Informe de calidad y viabilidad | Casos críticos superados y supuestos explícitos | Matriz ISO/IEC 25010 y cálculo financiero |

# Capítulo 4. Diseño metodológico

## 4.1. Enfoque, tipo y diseño de investigación

La investigación será **aplicada y de enfoque predominantemente cuantitativo**, complementada con datos cualitativos para interpretar requisitos. Se adopta un estudio de caso y una estrategia de investigación en ingeniería: construir un artefacto y evaluarlo frente a criterios definidos previamente. El diagnóstico institucional tendrá diseño no experimental y alcance descriptivo, porque no se manipularán las condiciones de trabajo del personal.

La evaluación del modelo tendrá un diseño experimental controlado. La unidad de análisis será cada registro del dataset o evento de laboratorio; los factores serán el algoritmo y su configuración; y las variables de respuesta serán F1, precisión, recall, FPR y latencia. Las particiones, semillas y condiciones se mantendrán constantes para que la comparación sea justa.

Scrum organizará el desarrollo del artefacto y no sustituirá el diseño de investigación. Esta distinción evita presentar una secuencia de fases en cascada como si fuera un método ágil y permite vincular cada incremento con evidencia verificable.

## 4.2. Población, muestra y unidades de análisis

La población institucional prevista estará constituida por el encargado de TI o rol equivalente y por el personal que utilice los activos incluidos en el diagnóstico. Como no existe un censo validado de DESMART, no se fija un número de participantes. El marco muestral deberá construirse durante la autorización inicial y documentar criterios de inclusión, exclusión y tasa de respuesta.

Se prevé una selección intencional del responsable técnico por su conocimiento del contexto. Para la encuesta se invitará al personal que cumpla los criterios definidos; si la población accesible es pequeña se procurará un censo, y si no lo es se justificará el procedimiento muestral antes de aplicar el instrumento. Al tratarse de un estudio de caso no probabilístico, los resultados no se generalizarán estadísticamente a otras organizaciones.

En el experimento tecnológico, las unidades serán los registros de NSL-KDD y los eventos EVE JSON generados o capturados en el laboratorio. En las pruebas funcionales, las unidades serán los casos de prueba asociados a requisitos. El tamaño de cada conjunto y las exclusiones se reportarán antes de interpretar las métricas.

## 4.3. Técnicas e instrumentos de recolección

Tabla: Técnicas, instrumentos y productos esperados
| Técnica | Instrumento | Aplicación prevista | Producto |
| --- | --- | --- | --- |
| Revisión documental | Ficha de fuentes y matriz de antecedentes | Literatura, normas y documentación técnica | Referencias verificadas y decisiones justificadas |
| Entrevista semiestructurada | Guía del anexo A | Encargado de TI o rol equivalente | Caracterización, activos, procesos y restricciones |
| Encuesta | Cuestionario del anexo B | Personal seleccionado con consentimiento | Frecuencias sobre herramientas, alertas y necesidades |
| Observación de laboratorio | Lista de verificación del entorno | Servicios y recursos propios | Configuración y condiciones de ejecución |
| Experimento ML | Protocolo de entrenamiento y prueba | Random Forest, SVM y MLP | Métricas, artefactos y matriz de confusión |
| Prueba de software | Matriz de casos y criterios ISO/IEC 25010 | API, integración, seguridad y aceptación | Resultados, defectos y evidencias |

Los instrumentos serán revisados por el docente antes de su aplicación. Si se realiza una prueba piloto, se registrarán los cambios de redacción y no se mezclarán respuestas piloto con el conjunto final sin justificación. Ninguna entrevista o encuesta se presenta como ya ejecutada.

## 4.4. Procedimiento y análisis de datos

El diagnóstico seguirá cuatro actividades: autorización y consentimiento; aplicación de instrumentos; sistematización anonimizada; y contraste de hallazgos con los requisitos. Las respuestas abiertas se agruparán por categorías temáticas. Las preguntas cerradas se resumirán mediante frecuencias, porcentajes y medidas descriptivas cuando sean pertinentes, siempre indicando el número de respuestas válidas.

El experimento ML registrará el flujo desde la obtención del dataset hasta la inferencia. Se comprobará la ausencia de duplicados entre particiones, se ajustará el preprocesamiento solo con entrenamiento y se conservarán los artefactos. Las diferencias de métricas se interpretarán junto con el soporte de cada clase y la matriz de confusión. No se seleccionará el mejor modelo únicamente por accuracy.

Las pruebas de software utilizarán identificadores vinculados a requisitos. Cada caso incluirá precondición, entrada, resultado esperado, resultado observado y evidencia. Los fallos se clasificarán por severidad y se repetirán después de la corrección. Los datos personales de prueba serán ficticios o estarán seudonimizados.

## 4.5. Desarrollo iterativo con Scrum

![Ciclo iterativo de Scrum adaptado](figuras/fig05_scrum.png)

El estudiante **Adalit Ticona Torrez** asumirá la autogestión, el diseño, la programación, las pruebas y la documentación. Priorizará el backlog considerando valor y riesgo, mientras el docente revisará los incrementos en las fechas acordadas. Las ceremonias se adaptarán sin inventar reuniones de equipo: la planificación y revisión producirán registros breves; el seguimiento se hará tres veces por semana; y la retrospectiva identificará mejoras concretas.

Tabla: Plan de sprints e incrementos del compromiso mínimo
| Sprint | Propósito | Incremento verificable |
| --- | --- | --- |
| 1 | Diagnóstico y backlog | Autorización, instrumentos revisados, historias y criterios iniciales |
| 2 | Arquitectura y datos | Contrato JSON, modelo de datos, repositorio y entorno reproducible |
| 3 | Identidad y roles | Inicio de sesión, RBAC, usuarios y pruebas de permisos |
| 4 | Alertas y reportes | Consulta, estados, baja lógica, auditoría y reporte inicial |
| 5 | Dataset y baseline | NSL-KDD documentado, pipeline y Random Forest de referencia |
| 6 | Comparación de modelos | SVM y MLP, métricas comparables y selección preliminar |
| 7 | Evaluación del modelo | Prueba separada, matrices, análisis de errores y artefacto final |
| 8 | Servicio de inferencia | API de predicción, validación, tiempos y pruebas unitarias |
| 9 | Integración Suricata | Evento EVE JSON normalizado y alerta persistida |
| 10 | Integración web | Visualización, filtrado, trazabilidad y reporte del evento |
| 11 | Calidad y seguridad | Pruebas E2E, RBAC, ISO/IEC 25010 y corrección de defectos |
| 12 | Evaluación y cierre | Viabilidad, documentación, reproducibilidad y demostración |

Una historia estará terminada cuando tenga criterios de aceptación comprobados, código versionado, pruebas registradas, documentación actualizada y una demostración del incremento. Las extensiones IoT, anti-phishing y auditoría web ingresarán al backlog solo después de aceptar el compromiso mínimo y reestimar el tiempo.

## 4.6. Plan de pruebas basado en ISO/IEC 25010

Tabla: Características de calidad, pruebas y criterios de aceptación
| Característica | Prueba representativa | Criterio de aceptación previo |
| --- | --- | --- |
| Idoneidad funcional | Recorridos de usuarios, alertas y reportes | 100 % de casos críticos superados y requisitos trazados |
| Eficiencia de desempeño | Inferencia y consulta de alertas | Inferencia < 5 s por evento en condiciones documentadas |
| Fiabilidad | Entrada inválida, servicio ML no disponible y reintento | Error controlado, sin pérdida silenciosa ni corrupción de datos |
| Seguridad | Autenticación, RBAC, sesión y auditoría | 100 % de accesos no autorizados bloqueados; acciones críticas auditadas |
| Usabilidad | Tareas de administrador y analista | Finalización sin ayuda y registro de errores de interacción |
| Mantenibilidad | Pruebas unitarias, revisión estática y modularidad | Reglas del dominio aisladas y cambios acompañados de pruebas |
| Portabilidad | Despliegue en entorno limpio documentado | Instalación reproducible con la guía y dependencias fijadas |

Los resultados se expresarán como evidencia, no como una certificación ISO. Para usabilidad se documentará número de participantes, tareas, tasa de finalización y observaciones; no se atribuirá satisfacción sin aplicar el cuestionario correspondiente.

## 4.7. Estimación de esfuerzo, costos y escenario financiero

### 4.7.1. Estimación COCOMO II

Se adopta una estimación preliminar de **1,5 KLOC de código nuevo o adaptado**, apoyado en frameworks y componentes existentes. Se usa A = 2,94; B = 0,91; suma de factores de escala ΣSF = 10 por tratarse de un prototipo precedente, flexible y desarrollado por una sola persona; multiplicadores de esfuerzo nominales ΠEM = 1; C = 3,67; y F = 0,30. Estos supuestos deberán reemplazarse por mediciones del proyecto cuando estén disponibles.

```
E = 0,91 + 0,01 × 10 = 1,01
PM = 2,94 × (1,5 KLOC)^1,01 × 1 = 4,43 personas-mes
TDEV = 3,67 × (4,43)^0,30 = 5,73 meses
Esfuerzo aproximado = 4,43 × 152 = 673 horas
```

El resultado es compatible con una planificación de seis meses solo si el tamaño se mantiene acotado y se reutilizan componentes. Un aumento a tres sistemas completos invalidaría estos supuestos y exigiría una nueva estimación (Boehm et al., 2000).

Tabla: Presupuesto económico preliminar del escenario académico
| Concepto | Base de cálculo | Importe (Bs) |
| --- | --- | --- |
| Trabajo de análisis, desarrollo y evaluación | 673 h × Bs 20/h como costo de oportunidad | 13.460 |
| Electricidad y conectividad | Estimación global para laboratorio | 540 |
| Almacenamiento y respaldos | Medios y copias de seguridad | 500 |
| Documentación y materiales | Impresión y recursos de demostración | 300 |
| Reserva para imprevistos | Ajuste de estimación y repetición de pruebas | 3.200 |
| **Total estimado** | **Escenario; no gasto verificado de DESMART** | **18.000** |

El equipo de desarrollo se considera disponible y el software no tiene costo de licencia. El costo de oportunidad no implica un desembolso realizado. Las cantidades sirven para evaluar el escenario y deberán sustituirse por cotizaciones y registros si se ejecuta una implantación.

### 4.7.2. Escenario VAN y TIR

Para ilustrar la evaluación financiera se plantea un horizonte de tres años, inversión económica inicial de Bs 18.000, tasa de descuento anual del 10 % y flujo neto anual de Bs 9.000. Este último se compone de un ahorro hipotético de 450 horas de revisión manual valorizadas a Bs 24/h (Bs 10.800), menos Bs 1.800 de operación y mantenimiento. **Son supuestos académicos, no beneficios comprobados de DESMART.**

```
VAN = −18.000 + 9.000/(1,10) + 9.000/(1,10)² + 9.000/(1,10)³
VAN = Bs 4.381,67
TIR = 23,38 % anual
Periodo simple de recuperación = 18.000 / 9.000 = 2 años
```

Bajo este escenario, el VAN positivo y la TIR superior a la tasa de descuento indicarían viabilidad financiera. La conclusión no es una promesa de rentabilidad: cambia si disminuyen las horas ahorradas, aumentan los costos o no existe apropiación del sistema.

Tabla: Sensibilidad del VAN a tres flujos netos anuales
| Escenario | Flujo neto anual (Bs) | VAN a 10 % y tres años (Bs) | Interpretación |
| --- | --- | --- | --- |
| Conservador | 6.000 | −3.078,89 | No recupera la inversión en términos descontados |
| Base | 9.000 | 4.381,67 | Resultado positivo bajo los supuestos declarados |
| Favorable | 12.000 | 11.842,22 | Mayor holgura, también condicionada a validación |

## 4.8. Riesgos y estrategias de respuesta

Tabla: Registro de riesgos del proyecto
| Riesgo | Probabilidad / impacto | Respuesta y señal de control |
| --- | --- | --- |
| Alcance excesivo para una persona | Media / alta | Proteger el compromiso mínimo; extensiones solo tras aceptación y reestimación |
| F1 inferior a la meta | Media / alta | Comparar modelos, revisar atributos y errores; reportar el resultado sin manipular particiones |
| Falsos positivos elevados | Media / alta | Ajustar umbral con validación, analizar FPR y mantener revisión humana |
| Dataset poco representativo | Alta / alta | Declarar limitación, separar prueba oficial y evitar generalización a producción |
| Elasticsearch consume demasiada memoria | Media / media | Limitar heap y volumen; usar PostgreSQL como historial esencial |
| Datos institucionales no disponibles | Alta / media | Mantener el caso académico, no inventar cifras y aplicar instrumentos solo con autorización |
| Fallo de integración entre servicios | Media / alta | Contratos JSON, timeouts, registros y pruebas con adaptadores controlados |
| Pérdida de trazabilidad por baja física | Baja / alta | Baja lógica, auditoría, permisos restringidos y política de retención |
| Retraso de aprendizaje tecnológico | Media / media | Baselines tempranos, documentación y reducción de funciones opcionales |

# Capítulo 5. Desarrollo del proyecto

## 5.1. Análisis de requisitos

El desarrollo se especifica como una propuesta verificable y no como una implementación ya aceptada por DESMART. Los requisitos podrán refinarse después del diagnóstico, siempre manteniendo la trazabilidad con los objetivos y sin ampliar el compromiso mínimo sin una nueva estimación.

### 5.1.1. Actores y permisos

Tabla: Actores y responsabilidades
| Actor | Responsabilidades | Restricción principal |
| --- | --- | --- |
| Administrador | Gestionar usuarios, roles y accesos; revisar auditoría | No modifica resultados del modelo |
| Analista de seguridad | Consultar eventos, gestionar alertas y generar reportes | No administra cuentas ni roles |
| Servicio IDS | Normalizar, clasificar y publicar resultados | Acceso limitado a operaciones de integración |
| Suricata | Generar eventos EVE JSON en el laboratorio | No es un actor humano ni toma decisiones de negocio |
| Docente revisor | Revisar incrementos y evidencias | No se contabiliza como miembro del equipo operativo |

### 5.1.2. Requerimientos funcionales

Tabla: Requerimientos funcionales del compromiso mínimo
| Código | Requerimiento | Criterio resumido |
| --- | --- | --- |
| RF-01 | Autenticar usuarios y cerrar sesión | Credenciales válidas, sesión con vencimiento y errores sin revelar datos |
| RF-02 | Gestionar usuarios y asignar roles | Crear, editar, desactivar y restaurar con permiso administrador |
| RF-03 | Aplicar RBAC en rutas y operaciones | Denegar acciones fuera del rol y registrar el intento |
| RF-04 | Recibir y validar eventos EVE JSON | Rechazar entradas inválidas con detalle controlado |
| RF-05 | Normalizar atributos de red | Producir el contrato JSON versionado y conservar el origen |
| RF-06 | Clasificar eventos con el modelo seleccionado | Devolver clase, probabilidad, versión y latencia |
| RF-07 | Generar alertas trazables | Relacionar evento, predicción, severidad y fecha |
| RF-08 | Consultar y filtrar alertas | Filtrar por periodo, estado y severidad |
| RF-09 | Cambiar estado y aplicar baja lógica | Mantener historial, `deleted_at` y auditoría |
| RF-10 | Registrar acciones críticas | Guardar actor, entidad, fecha, acción y resultado |
| RF-11 | Generar y exportar reportes | Aplicar filtros y mostrar totales verificables |
| RF-12 | Registrar métricas de inferencia y pruebas | Conservar condiciones, tamaño de muestra y resultados |

### 5.1.3. Requerimientos no funcionales

Tabla: Requerimientos no funcionales y verificación
| Código | Requerimiento | Verificación |
| --- | --- | --- |
| RNF-01 | La inferencia debe tardar menos de 5 s por evento en el entorno documentado | Media, mediana y p95 con muestra registrada |
| RNF-02 | Las contraseñas deben almacenarse con hash seguro | Revisión de configuración y prueba de autenticación |
| RNF-03 | Los datos deben validarse en cliente y servidor | Casos con entradas inválidas y límites |
| RNF-04 | Los fallos externos deben producir errores controlados | Prueba con ML o Elasticsearch no disponible |
| RNF-05 | El código del dominio debe permanecer independiente de frameworks | Revisión de dependencias y pruebas aisladas |
| RNF-06 | La interfaz debe presentar etiquetas y mensajes comprensibles | Tareas de aceptación con observaciones |
| RNF-07 | El despliegue debe ser reproducible | Instalación desde entorno limpio siguiendo la guía |
| RNF-08 | Los datos de prueba deben ser ficticios, públicos o seudonimizados | Revisión de datasets y registros antes de pruebas |

## 5.2. Modelo conceptual de la solución

El núcleo relaciona usuarios, roles, eventos de red, alertas, reportes y auditoría. Un evento puede originar una alerta; un usuario autorizado puede gestionarla; y un reporte agrupa información de un periodo sin alterar el evento original.

![Modelo conceptual de datos](figuras/fig06_modelo_conceptual.png)

## 5.3. Diagramas y especificaciones de casos de uso

### 5.3.1. CU-01 Autenticar usuario

![Caso de uso: autenticar usuario](figuras/fig07_cu_autenticar.png)

Tabla: CU-01 Autenticar usuario
| Campo | Descripción |
| --- | --- |
| Actores | Usuario y servicio de autenticación |
| Propósito | Establecer una sesión con los permisos correspondientes al rol |
| Precondiciones | Usuario registrado y activo; servicio disponible |
| Flujo principal | 1) Ingresar credenciales. 2) Validar formato. 3) Verificar hash y estado. 4) Obtener rol. 5) Emitir sesión. 6) Mostrar panel |
| Flujos alternativos | Credenciales inválidas: mensaje genérico. Usuario inactivo: denegar. Servicio no disponible: error controlado |
| Postcondiciones | Sesión válida o acceso denegado; intento registrado sin exponer secretos |
| Trazabilidad | RF-01, RF-03, RF-10; RNF-02 y RNF-04 |

### 5.3.2. CU-02 Gestionar usuarios y roles

![Caso de uso: gestionar usuarios y roles](figuras/fig08_cu_usuarios.png)

Tabla: CU-02 Gestionar usuarios y roles
| Campo | Descripción |
| --- | --- |
| Actor principal | Administrador |
| Propósito | Mantener cuentas, roles y estado de acceso con trazabilidad |
| Precondiciones | Sesión administrativa válida |
| Flujo principal | 1) Consultar usuarios. 2) Seleccionar alta o edición. 3) Validar datos y rol. 4) Guardar cambios. 5) Registrar auditoría. 6) Actualizar listado |
| Flujos alternativos | Correo duplicado: rechazar. Rol inexistente: cancelar. Último administrador: impedir desactivación. Restauración: limpiar baja lógica |
| Postcondiciones | Cuenta actualizada y acción disponible en auditoría |
| Trazabilidad | RF-02, RF-03 y RF-10; RNF-02 y RNF-03 |

### 5.3.3. CU-03 Ingerir y normalizar eventos

![Caso de uso: ingerir y normalizar eventos](figuras/fig09_cu_ingesta.png)

Tabla: CU-03 Ingerir y normalizar eventos
| Campo | Descripción |
| --- | --- |
| Actores | Suricata, servicio IDS y Elasticsearch |
| Propósito | Convertir un evento EVE JSON en el contrato común sin perder el origen |
| Precondiciones | Captura activa y esquema JSON disponible |
| Flujo principal | 1) Recibir evento. 2) Validar campos. 3) Extraer atributos. 4) Asignar identificador y fecha. 5) Conservar payload original. 6) Persistir evento normalizado |
| Flujos alternativos | JSON inválido: rechazar y registrar. Campo opcional ausente: valor nulo documentado. Almacenamiento no disponible: reintento limitado y error visible |
| Postcondiciones | Evento válido disponible para inferencia y consulta |
| Trazabilidad | RF-04, RF-05, RF-10 y RF-12; RNF-03 y RNF-04 |

### 5.3.4. CU-04 Detectar y clasificar anomalías

![Caso de uso: detectar y clasificar anomalías](figuras/fig10_cu_deteccion.png)

Tabla: CU-04 Detectar y clasificar anomalías
| Campo | Descripción |
| --- | --- |
| Actores | Servicio IDS, modelo ML y API SIC-ML |
| Propósito | Clasificar un evento como normal o ataque y generar una alerta trazable |
| Precondiciones | Modelo y transformadores cargados; evento normalizado |
| Flujo principal | 1) Preparar vector. 2) Ejecutar predicción. 3) Obtener probabilidad. 4) Calcular severidad. 5) Registrar latencia. 6) Persistir alerta vinculada |
| Flujos alternativos | Atributos insuficientes: marcar no clasificable. Modelo no disponible: conservar evento y mostrar degradación. Latencia ≥ 5 s: registrar incumplimiento |
| Postcondiciones | Resultado y alerta disponibles para revisión; nunca se ejecuta contención automática |
| Trazabilidad | RF-06, RF-07, RF-10 y RF-12; RNF-01 y RNF-04 |

### 5.3.5. CU-05 Gestionar alertas

![Caso de uso: gestionar alertas](figuras/fig11_cu_alertas.png)

Tabla: CU-05 Gestionar alertas
| Campo | Descripción |
| --- | --- |
| Actor principal | Analista de seguridad |
| Propósito | Consultar, revisar y actualizar el ciclo de vida de las alertas |
| Precondiciones | Sesión válida con rol analista o administrador |
| Flujo principal | 1) Aplicar filtros. 2) Seleccionar alerta. 3) Revisar evento y predicción. 4) Cambiar estado o asignar. 5) Confirmar. 6) Registrar auditoría |
| Flujos alternativos | Baja lógica: confirmar y establecer `deleted_at`. Permiso insuficiente: denegar. Error de base de datos: revertir transacción |
| Postcondiciones | Alerta actualizada, historial conservado y listado refrescado |
| Trazabilidad | RF-03, RF-08, RF-09 y RF-10; RNF-03 y RNF-04 |

### 5.3.6. CU-06 Generar reportes

![Caso de uso: generar reportes](figuras/fig12_cu_reportes.png)

Tabla: CU-06 Generar reportes
| Campo | Descripción |
| --- | --- |
| Actor principal | Analista de seguridad |
| Propósito | Consolidar alertas y métricas en un reporte filtrado y exportable |
| Precondiciones | Sesión válida y datos disponibles en el periodo |
| Flujo principal | 1) Definir periodo y filtros. 2) Consultar alertas. 3) Calcular totales por estado y severidad. 4) Generar vista previa. 5) Exportar. 6) Registrar generación |
| Flujos alternativos | Sin datos: informe informativo con resultado cero. Filtro inválido: solicitar corrección. Exportación fallida: conservar la consulta y mostrar error |
| Postcondiciones | Reporte reproducible con filtros, fecha, usuario y totales |
| Trazabilidad | RF-03, RF-10, RF-11 y RF-12; RNF-04 y RNF-06 |

## 5.4. Diagramas de secuencia

La secuencia de autenticación muestra la verificación de credenciales, rol y estado antes de emitir la sesión. Los mensajes de error no deben revelar si una cuenta concreta existe.

![Secuencia: inicio de sesión y autorización](figuras/fig13_seq_login.png)

La secuencia IDS conserva la relación entre evento, vector, predicción y alerta. La latencia se mide en el servicio y se asocia a la versión del modelo; una indisponibilidad no elimina el evento recibido.

![Secuencia: inferencia IDS y generación de alerta](figuras/fig14_seq_ids.png)

La baja lógica se realiza dentro de una transacción y exige autorización. El registro de auditoría conserva la acción incluso cuando la alerta deja de aparecer en las vistas activas.

![Secuencia: gestión y baja lógica de alerta](figuras/fig15_seq_alerta.png)

## 5.5. Diagrama de estado de una alerta

El ciclo permitido es nueva → en revisión → confirmada o falso positivo → resuelta. La baja lógica es una operación administrativa separada de la clasificación: no convierte un ataque en falso positivo ni elimina evidencias.

![Estado: ciclo de vida de una alerta](figuras/fig16_estado_alerta.png)

## 5.6. Diagrama de clases del dominio

Las entidades encapsulan reglas y evitan que la interfaz modifique directamente campos críticos. Los repositorios y servicios externos se acceden mediante puertos, manteniendo el dominio independiente de PostgreSQL, Elasticsearch y los frameworks web.

![Diagrama de clases del dominio](figuras/fig17_clases.png)

## 5.7. Diagramas de arquitectura de alto y bajo nivel

En el nivel alto se distinguen actores, aplicación, núcleo y adaptadores. En el nivel bajo se precisan rutas, controladores, servicios de aplicación, puertos, adaptadores y entidades. Esta descomposición permite asignar pruebas a cada responsabilidad.

![Arquitectura de alto nivel](figuras/fig18_alto_nivel.png)

![Componentes de bajo nivel](figuras/fig19_bajo_nivel.png)

## 5.8. Modelos lógico y físico de datos

El modelo lógico establece claves, relaciones y atributos de auditoría. El físico incluye restricciones de unicidad y dominio, índices para consultas por estado y fecha, vistas de registros activos y una política de retención. Las direcciones IP y demás datos potencialmente identificables tendrán acceso y conservación limitados.

![Modelo lógico de datos y cardinalidades](figuras/fig20_modelo_logico.png)

![Modelo físico: índices, restricciones y retención](figuras/fig21_modelo_fisico.png)

## 5.9. Pipeline de Machine Learning

El pipeline separa preparación, evaluación y uso del modelo. El conjunto de prueba no participa en la selección. El artefacto publicado incluirá modelo, transformadores, lista de atributos, versión y métricas; la inferencia rechazará vectores incompatibles.

![Pipeline de entrenamiento, evaluación e inferencia](figuras/fig22_pipeline_ml.png)

## 5.10. Trazabilidad de requisitos y pruebas

Tabla: Trazabilidad preliminar entre objetivos, requisitos y pruebas
| Objetivo | Requisitos | Prueba principal | Evidencia esperada |
| --- | --- | --- | --- |
| OE1 | RF-04, RF-05, RNF-05 y RNF-07 | Validación del contrato y despliegue limpio | Esquema, guía y registro de instalación |
| OE2 | RF-01 a RF-03 y RF-08 a RF-11 | Autenticación, RBAC, alertas y reportes | Casos funcionales y auditoría |
| OE3 | RF-06 y RF-12 | Comparación controlada de RF, SVM y MLP | Métricas y matrices por modelo |
| OE4 | RF-04 a RF-07 y RNF-01 | E2E desde EVE JSON hasta alerta | Log de latencia y alerta vinculada |
| OE5 | RNF-01 a RNF-08 | Matriz ISO/IEC 25010 y revisión financiera | Resultados, defectos y cálculos reproducibles |

## 5.11. Entregables

- Informe académico con estructura, antecedentes, diseño teórico y metodológico.
- Código fuente versionado en GitHub, con historial y guía de despliegue.
- Módulo administrativo con usuarios, roles, alertas, auditoría y reportes.
- Pipeline reproducible y artefactos de los modelos comparados.
- Servicio de inferencia e integración con Suricata en el laboratorio.
- Matriz de pruebas ISO/IEC 25010, métricas, defectos y evidencias.
- Instrumentos de diagnóstico, cálculos COCOMO II, VAN y TIR y registro de riesgos.

No se incluye como entregable obligatorio un prototipo físico IoT, un módulo anti-phishing ni un escáner de vulnerabilidades. Esos productos pertenecen a la etapa de ampliación.

# Conclusiones preliminares

La revisión del proyecto permite establecer una propuesta coherente entre problema, objetivos, alcance, arquitectura y evaluación. La concentración en el módulo administrativo y el IDS reduce la dispersión del trabajo y conserva un recorrido completo cuyos resultados pueden comprobarse mediante requisitos, métricas y pruebas.

La literatura respalda la comparación de modelos, pero también exige cautela: una puntuación obtenida en NSL-KDD no demuestra eficacia en producción. Por ello, la investigación distingue metas de resultados y exige documentar dataset, particiones, métricas, latencia, errores y limitaciones. La aplicación de ISO/IEC 25010 complementa la evaluación predictiva con criterios de seguridad, fiabilidad y mantenibilidad.

El caso DESMART queda delimitado como académico debido a la ausencia de datos institucionales verificados. Esta decisión evita fabricar antecedentes, pero también impide extraer conclusiones sobre incidentes o rentabilidad reales. La entrevista, la encuesta y la autorización deberán completarse antes de cualquier interpretación institucional. Las cifras COCOMO II, VAN y TIR presentadas constituyen estimaciones de escenario y no resultados financieros observados.

# Recomendaciones

- Validar con el docente la denominación y naturaleza académica del caso antes de presentar el informe como proyecto institucional.
- Aplicar los instrumentos y completar el inventario de activos, usuarios y procesos únicamente con autorización y consentimiento.
- Proteger el compromiso mínimo durante los doce sprints y reestimar cualquier ampliación antes de incorporarla.
- Publicar métricas desfavorables y defectos encontrados, sin ajustar particiones para alcanzar artificialmente F1 ≥ 0,90.
- Revisar la normativa vigente y sectorial antes de tratar datos reales o desplegar el prototipo fuera del laboratorio.
- Mantener IoT, anti-phishing y auditoría web como trabajos futuros hasta aceptar el recorrido extremo a extremo del IDS y la administración.

# Bibliografía

Almaraz-Rivera, J. G., Pérez-Díaz, J. A., Cantoral-Ceballos, J. A., Botero, J. F., & Trejo, L. A. (2022). Toward the protection of IoT networks: Introducing the LATAM-DDoS-IoT dataset. *IEEE Access, 10*, 106909–106920. https://doi.org/10.1109/ACCESS.2022.3211513

Alromaihi, N., Rouached, M., & Akremi, A. (2025). Design and analysis of an effective architecture for machine learning based intrusion detection systems. *Network, 5*(2), 13. https://doi.org/10.3390/network5020013

Amirkhanova, G., Ismailov, S., Amirkhanov, A., Adilzhanova, S., Zhasuzakova, M., & Chen, S. (2026). A lightweight, end-to-end encrypted data pipeline for IIoT: An AES-GCM implementation for ESP32, MQTT, and Raspberry Pi. *Information, 17*(1), 33. https://doi.org/10.3390/info17010033

Angelina, D. D. M., & Marcus, R. D. (2026). Comparative analysis of AES-GCM and ChaCha20-Poly1305 in IoT data encryption based on ESP32. *Jurnal Teknologi Informasi dan Terapan, 13*(1).

Boehm, B. W., Abts, C., Brown, A. W., Chulani, S., Clark, B. K., Horowitz, E., Madachy, R., Reifer, D. J., & Steece, B. (2000). *Software cost estimation with COCOMO II*. Prentice Hall.

Buczak, A. L., & Guven, E. (2016). A survey of data mining and machine learning methods for cyber security intrusion detection. *IEEE Communications Surveys & Tutorials, 18*(2), 1153–1176. https://doi.org/10.1109/COMST.2015.2494502

Calderon Ari, R., & Naira Chinchay, D. (2025). *Sistema de detección de intrusos con machine learning para detección de ataques en redes del sector industrial, Lima – 2025* [Tesis de pregrado, Universidad César Vallejo].

Carrizo Garcia, L. E., & Álvarez Galarza, M. D. (2024). Uso de software libre y Machine Learning para mejorar la detección de intrusos en una red. *Polo del Conocimiento, 9*(10), 647–670.

Celi Sandoya, A. M. (2023). *Soluciones de ciberseguridad contra los ataques a redes IoT en América Latina, una revisión sistemática de la literatura (2018–2023)* [Trabajo de grado, Universidad Politécnica Salesiana].

Chelloug, S. A. (2024). A robust approach for multi classification-based intrusion detection through stacking deep learning models. *Computers, Materials & Continua, 79*(3), 4845–4861. https://doi.org/10.32604/cmc.2024.051539

Estado Plurinacional de Bolivia. (2009). *Constitución Política del Estado*, arts. 21 y 130. https://www.lexivox.org/norms/BO-CPE-20090207.html

Estado Plurinacional de Bolivia. (2011). *Ley N.º 164 General de Telecomunicaciones, Tecnologías de Información y Comunicación*, arts. 73 y 74. https://www.lexivox.org/norms/BO-L-N164.html

Ghalechyan, H., Israyelyan, E., Arakelyan, A., Hovhannisyan, G., & Davtyan, A. (2024). Phishing URL detection with neural networks: An empirical study. *Scientific Reports, 14*, 25134. https://doi.org/10.1038/s41598-024-74725-6

International Organization for Standardization. (2023). *ISO/IEC 25010:2023 Systems and software engineering — Systems and software Quality Requirements and Evaluation (SQuaRE) — Product quality model*. https://www.iso.org/standard/78176.html

Sánchez Mojica, K. Y., Barrientos Monsalve, E. J., & Cordero Díaz, M. C. (2025). Modelo de inteligencia artificial para la detección de intrusiones según características de la red y prácticas de los usuarios. *Revista Logos Ciencia & Tecnología, 18*(1), 36–48. https://doi.org/10.22335/rlct.v18i1.2250

Scarfone, K., & Mell, P. (2007). *Guide to intrusion detection and prevention systems (IDPS)* (NIST SP 800-94). National Institute of Standards and Technology. https://doi.org/10.6028/NIST.SP.800-94

Schwaber, K., & Sutherland, J. (2020). *The Scrum Guide: The definitive guide to Scrum: The rules of the game*. https://scrumguides.org/scrum-guide.html

Sharafaldin, I., Lashkari, A. H., & Ghorbani, A. A. (2018). Toward generating a new intrusion detection dataset and intrusion traffic characterization. *Proceedings of the 4th International Conference on Information Systems Security and Privacy*, 108–116. https://doi.org/10.5220/0006639801080116

Sommer, R., & Paxson, V. (2010). Outside the closed world: On using machine learning for network intrusion detection. *2010 IEEE Symposium on Security and Privacy*, 305–316. https://doi.org/10.1109/SP.2010.25

Tavallaee, M., Bagheri, E., Lu, W., & Ghorbani, A. A. (2009). A detailed analysis of the KDD CUP 99 data set. *2009 IEEE Symposium on Computational Intelligence for Security and Defense Applications*, 1–6. https://doi.org/10.1109/CCISDA.2009.5356528

# Anexos

## Anexo A. Guía de entrevista semiestructurada al encargado de TI

**Condición:** instrumento propuesto, pendiente de revisión docente y aplicación con consentimiento. No se registrarán nombres, contraseñas, direcciones IP reales ni información sensible en las notas académicas.

- ¿Cuál es la actividad de la organización y qué procesos dependen de servicios informáticos?
- ¿Cuántas personas utilizan los sistemas incluidos y qué roles desempeñan?
- ¿Qué equipos, servidores, redes y servicios forman parte del inventario autorizado?
- ¿Qué herramientas de registro, monitoreo o detección se utilizan actualmente?
- ¿Cómo se reciben, revisan, asignan y cierran las alertas?
- ¿Qué incidentes documentados existen, sin incluir datos que comprometan la seguridad?
- ¿Cómo se crean, modifican y desactivan las cuentas de usuario?
- ¿Qué reportes de seguridad se elaboran y con qué frecuencia?
- ¿Qué dificultades presentan los falsos positivos o los eventos no revisados?
- ¿Qué datos personales pueden aparecer en los registros y qué controles de acceso y retención se aplican?
- ¿Qué restricciones técnicas, económicas y de tiempo condicionan un prototipo?
- ¿Qué criterios concretos permitirían considerar útil una demostración de SIC-ML?

La entrevista deberá sintetizarse mediante categorías y contrastarse con documentos autorizados. Las respuestas no se convertirán en hechos sin registrar fuente, fecha y contexto.

## Anexo B. Cuestionario para el personal seleccionado

**Instrucción:** marcar cada afirmación en una escala de 1 a 5: 1 = nunca o totalmente en desacuerdo; 2 = rara vez; 3 = algunas veces; 4 = casi siempre; 5 = siempre o totalmente de acuerdo. La opción “no aplica/no conozco” se registrará por separado. La participación será voluntaria y anónima.

- Conozco qué herramientas se utilizan para registrar eventos de seguridad.
- Las alertas llegan a la persona responsable de revisarlas.
- Puedo identificar el estado de atención de una alerta.
- La información necesaria para revisar un evento está concentrada en un mismo lugar.
- Los reportes actuales permiten conocer cantidad, severidad y periodo de las alertas.
- Las cuentas y permisos corresponden a las funciones de cada persona.
- Las cuentas se desactivan cuando una persona deja de requerir acceso.
- Las acciones administrativas quedan documentadas para su revisión.
- Los falsos positivos dificultan la revisión de alertas.
- La capacitación recibida es suficiente para interpretar una alerta.
- Un panel con filtros y trazabilidad facilitaría mi trabajo.
- Considero necesario conservar la revisión humana antes de cerrar una alerta.

Preguntas complementarias: ¿qué tarea de revisión consume más tiempo?, ¿qué información falta en los reportes actuales? y ¿qué riesgos de privacidad debería considerar el prototipo? El análisis reportará respuestas válidas, “no aplica” y tasa de respuesta.

## Anexo C. Protocolo resumido de experimentos y pruebas

Tabla: Casos de evaluación predefinidos
| Código | Entrada o condición | Resultado esperado | Evidencia |
| --- | --- | --- | --- |
| EXP-ML-01 | Particiones fijas y tres algoritmos | Métricas comparables sin fuga de datos | Semillas, configuración y métricas |
| EXP-LAT-01 | Muestra documentada de eventos | Latencia medida y comparación con 5 s | Media, mediana, p95 y tamaño muestral |
| E2E-IDS-01 | Evento EVE JSON válido | Evento normalizado, predicción y alerta vinculada | Identificadores y registros del flujo |
| E2E-IDS-02 | JSON inválido o atributos ausentes | Rechazo o marca controlada sin pérdida silenciosa | Respuesta y log de error |
| SEC-RBAC-01 | Analista intenta administrar usuarios | Acceso denegado y auditoría del intento | Código HTTP y registro |
| SEC-AUTH-01 | Usuario inactivo o credenciales inválidas | Acceso denegado con mensaje genérico | Resultado sin revelación de cuenta |
| ADM-ALR-01 | Cambio de estado y baja lógica | Historial conservado y ausencia en vista activa | Estado, `deleted_at` y auditoría |
| ADM-REP-01 | Filtros con y sin resultados | Totales correctos o informe vacío explícito | Reporte y consulta asociada |
| RES-SRV-01 | Modelo o Elasticsearch no disponible | Error visible, reintento limitado y datos conservados | Log y comportamiento de interfaz |
| UAB-01 | Tareas de administrador y analista | Finalización y observaciones documentadas | Hoja de tareas y resultados |

Toda ejecución registrará fecha, versión del código, entorno, responsable, resultado observado y desviaciones. Las evidencias se conservarán sin credenciales ni datos personales innecesarios.
