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
