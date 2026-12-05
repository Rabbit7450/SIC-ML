# 1. Introducción

## 1.1. Propósito del documento

El presente documento aplica el modelo de calidad de producto **ISO/IEC 25010:2023** al prototipo **SIC-ML —Sistema Integrado de Ciberseguridad con Machine Learning—**, desarrollado para el caso académico DESMART LTDA. Consolida los conceptos de la plantilla «APLICACIÓN DE LA 25010», las planillas de pruebas y las evidencias técnicas disponibles en una evaluación trazable y coherente con el proyecto.

La evaluación comprende dos perspectivas complementarias. La primera reproduce las planillas de **Puntos de Función (PF)** para estimar tamaño funcional. La segunda examina las nueve características ISO/IEC 25010:2023 mediante criterios de aceptación, revisión del código y ejecuciones técnicas. Ambas se mantienen separadas porque los PF no miden calidad, cobertura de pruebas ni porcentaje de funcionalidad correcta.

> **Alcance de la afirmación.** Evaluación académica basada en evidencias disponibles al 24 de noviembre de 2026. No representa certificación ISO, auditoría independiente, prueba de intrusión ni aceptación del sistema por una organización real.

## 1.2. Objeto de evaluación y delimitación

SIC-ML integra captura y normalización de eventos, clasificación mediante aprendizaje automático, gestión de alertas, usuarios y roles, auditoría y reportes. El compromiso mínimo comprende el módulo administrativo y el IDS con Machine Learning. IoT, anti-phishing y auditoría web se conservan como ampliaciones presentes en el repositorio; se evalúan cuando existe evidencia, pero sus resultados no se extrapolan al núcleo.

Tabla: Delimitación del objeto de evaluación
| Dimensión | Incluido | Excluido o condicionado |
| --- | --- | --- |
| Funciones | Usuarios, roles, alertas, reportes, auditoría, eventos EVE JSON e inferencia | Contención automática, bloqueo de activos y operación en producción |
| Ampliaciones | IoT, análisis anti-phishing y auditoría web defensiva con evidencia diferenciada | Atribuir sus resultados al compromiso mínimo |
| Datos | NSL-KDD, eventos sintéticos, artefactos y bitácora suministrada | Datos productivos, redes de terceros o información institucional no verificada |
| Calidad | Nueve características ISO/IEC 25010:2023 y métricas PF de la plantilla | Certificación, puntuación global inventada o generalización estadística |
| Entorno | Copia de trabajo local, base Git 849d50e del 23/11/2026 | Equivalencia exacta con el commit, debido a cambios locales posteriores |

## 1.3. Fuentes documentales y técnicas

Tabla: Fuentes utilizadas y finalidad dentro de la evaluación
| Fuente | Contenido aprovechado | Uso y precaución |
| --- | --- | --- |
| APLICACIÓN DE LA 25010.docx | Conceptos, ponderaciones, catorce factores y planillas 25–29 | Se reproduce su procedimiento y se corrige su interpretación como medida de calidad |
| Informe mejorado SIC-ML | Problema, objetivos, requisitos RF/RNF, arquitectura y plan de pruebas | Define el compromiso mínimo y los criterios previos |
| Pruebas_Caja_Negra_SIC-ML_Casos_de_Uso.xlsx | 29 casos derivados de diez casos de uso | Todos constan como PENDIENTE; no se sustituye su estado por inferencias |
| auditoria-sicml-2026-11-18.xlsx | 50 registros de actividad entre el 16 y el 18/11/2026 | Evidencia de trazabilidad muestral, no prueba exhaustiva de seguridad |
| Métricas NSL-KDD | Entrenamiento, selección por validación y evaluación oficial KDDTest+ | Los resultados oficiales se priorizan para contrastar la meta F1 |
| Código y documentación del repositorio | Arquitectura, esquema PostgreSQL, API, controles y guías | Evidencia estática; no equivale por sí sola a aceptación dinámica |
| Ejecuciones del 24/11/2026 | pytest anti-phishing, ESLint y compilación Next.js | Verificación acotada a la copia de trabajo examinada |

# 2. Marco conceptual

## 2.1. Calidad del producto software

ISO/IEC 25010:2023, dentro de la familia SQuaRE, proporciona un modelo para determinar qué propiedades del producto deben considerarse al evaluar su calidad. La calidad es el grado en que el sistema satisface necesidades explícitas e implícitas de las partes interesadas bajo condiciones especificadas. Por ello, una métrica aislada —accuracy, cantidad de funciones o una compilación exitosa— no basta para declarar calidad global.

La evaluación se apoya también en ISO/IEC 25040 como referencia del proceso: establecer requisitos de calidad, seleccionar medidas, obtener valores, compararlos con criterios y registrar conclusiones. «Verificado» exige ejecución con resultado; «evidencia estática» identifica soporte en código o documentos; y «pendiente» señala una verificación no ejecutada o no registrada.

## 2.2. Características del modelo ISO/IEC 25010:2023

Tabla: Características y subcaracterísticas del modelo de calidad de producto
| Característica | Definición aplicada a SIC-ML | Subcaracterísticas consideradas |
| --- | --- | --- |
| Idoneidad funcional | Funciones que cubren tareas y objetivos con resultados correctos y apropiados | Completitud, corrección y adecuación funcional |
| Eficiencia de desempeño | Respuesta, uso de recursos y capacidad durante inferencia, consultas y reportes | Comportamiento temporal, utilización de recursos y capacidad |
| Compatibilidad | Intercambio y operación compartida entre web, PostgreSQL, Suricata, ML, Elasticsearch, MQTT y correo | Coexistencia e interoperabilidad |
| Capacidad de interacción | Interacción de usuarios especificados para completar tareas en sus contextos de uso | Reconocimiento de adecuación, aprendibilidad, operabilidad, protección frente a errores, implicación, inclusividad, asistencia y autodescriptividad |
| Fiabilidad | Funcionamiento bajo condiciones y periodo especificados, incluso ante fallos y recuperación | Ausencia de fallos, disponibilidad, tolerancia a fallos y recuperabilidad |
| Seguridad | Protección de información y funciones, con acceso y uso atribuibles a actores autorizados | Confidencialidad, integridad, no repudio, responsabilidad, autenticidad y resistencia |
| Mantenibilidad | Efectividad y eficiencia para modificar, analizar y probar componentes sin introducir defectos | Modularidad, reusabilidad, analizabilidad, modificabilidad y capacidad de prueba |
| Flexibilidad | Adaptación del producto a entornos, requisitos y contextos cambiantes | Adaptabilidad, escalabilidad, instalabilidad y reemplazabilidad |
| Protección | Reducción de riesgos para personas, propiedad o entorno durante el uso del sistema | Restricción operativa, identificación de riesgos, seguridad a prueba de fallos, advertencia de peligros e integración segura |

La traducción de *safety* como **protección** evita confundirla con *security*, denominada **seguridad**. En SIC-ML la protección tiene alcance limitado: el prototipo no controla infraestructura crítica ni ejecuta respuesta automática, pero debe impedir pruebas no autorizadas, conservar supervisión humana y advertir el significado incierto de una predicción.

## 2.3. Correspondencia con la plantilla base

La plantilla entregada enumera seis características —funcionalidad, confiabilidad, usabilidad, eficiencia, mantenimiento y portabilidad— propias de una formulación anterior. El documento conserva esos conceptos como antecedente y los actualiza sin eliminar compatibilidad ni protección.

Tabla: Actualización conceptual de la plantilla al modelo 2023
| Concepto de la plantilla | Tratamiento en este documento |
| --- | --- |
| Funcionalidad | Idoneidad funcional; se distingue del tamaño obtenido mediante PF |
| Confiabilidad | Fiabilidad, con ausencia de fallos, disponibilidad, tolerancia y recuperabilidad |
| Usabilidad | Capacidad de interacción, denominación y alcance ampliados en la edición 2023 |
| Eficiencia | Eficiencia de desempeño, incluyendo tiempo, recursos y capacidad |
| Capacidad de mantenimiento | Mantenibilidad, con modularidad y capacidad de prueba además de modificación |
| Portabilidad | Flexibilidad, que incorpora adaptabilidad, escalabilidad, instalabilidad y reemplazabilidad |
| No incluida como característica independiente | Compatibilidad: coexistencia e interoperabilidad |
| Tratada parcialmente dentro de funciones defensivas | Seguridad como característica explícita del producto |
| No incluida | Protección (*safety*), evaluada según la aplicabilidad del prototipo |

## 2.4. Puntos de Función como medida complementaria

Los PF dimensionan funcionalidad desde la perspectiva del usuario mediante entradas externas, salidas externas, consultas, archivos lógicos internos e interfaces externas. Sirven para estimación y comparación de tamaño; no son una subcaracterística ISO/IEC 25010 ni una probabilidad de corrección. En consecuencia, el resultado de las planillas 25–29 se interpretará como **tamaño funcional estimado** y se contrastará por separado con pruebas de idoneidad funcional.

# 3. Método de evaluación

## 3.1. Enfoque y unidades de análisis

Se aplica una evaluación de producto de alcance académico, con revisión documental, análisis estático y ejecuciones técnicas selectivas. Las unidades de análisis son: requisitos RF-01 a RF-12 y RNF-01 a RNF-08; casos de prueba CP-CU01 a CP-CU10; servicios y rutas de la aplicación; siete grupos lógicos de PostgreSQL; ejecuciones automatizadas; y registros del experimento NSL-KDD.

La unidad de una prueba funcional es un caso con precondición, entrada, resultado esperado, resultado observado y evidencia. La unidad del experimento ML es un registro del conjunto de datos. La unidad de latencia debe ser un evento procesado de extremo a extremo, acompañado por versión del modelo y condiciones del equipo. No se mezclan estas unidades en un porcentaje global.

## 3.2. Escala de evidencia

Tabla: Escala utilizada para calificar el estado de cada verificación
| Código | Estado | Significado | Regla de interpretación |
| --- | --- | --- | --- |
| V | Verificado | Existe ejecución fechada y resultado compatible con el criterio dentro de su alcance | No se transfiere automáticamente a otros módulos o entornos |
| MD | Medido con desviación | Existe medición, pero no alcanza el criterio previo | Se informa el valor y la brecha; no se elimina del análisis |
| EE | Evidencia estática | Código, configuración, artefacto o documento sustenta la propiedad | Requiere prueba dinámica antes de afirmar aceptación |
| P | Pendiente | La ejecución no fue realizada o no consta en las fuentes | No se interpreta como fallo ni como aprobación |
| NA | No aplicable justificado | La medida no corresponde al contexto evaluado | Debe explicitarse la razón y revisarse si cambia el alcance |

No se calcula una nota total promediando estos estados. Una media ocultaría riesgos críticos y mezclaría evidencias de naturaleza distinta. La valoración final se expresa mediante hallazgos, desviaciones y prioridades de mejora.

## 3.3. Criterios de aceptación previos

Tabla: Criterios operativos derivados de los requisitos y del plan de pruebas
| Área | Indicador | Criterio | Fuente |
| --- | --- | --- | --- |
| Funcionalidad crítica | Casos críticos superados | 100 %, con requisitos trazados y defectos críticos cerrados | Plan ISO del informe, sección 4.6 |
| Desempeño ML | F1 de la clase ataque | Igual o superior a 0,90 como meta experimental | Objetivo específico 3 |
| Inferencia | Media, mediana y p95 por evento | Latencia inferior a 5 s en el entorno documentado, con muestra registrada | RNF-01 |
| Seguridad de acceso | Accesos no autorizados bloqueados | 100 % de los casos previstos, sin omisión por ruta directa | Plan ISO y RF-03 |
| Auditoría | Acciones críticas registradas | Actor, entidad, fecha, acción y resultado recuperables | RF-10 |
| Fiabilidad | Fallos externos controlados | Sin pérdida silenciosa, bloqueo ni corrupción de datos | RNF-04 |
| Interacción | Tareas de administrador y analista | Finalización sin ayuda y errores de interacción documentados | RNF-06 y UAB-01 |
| Flexibilidad | Instalación desde entorno limpio | Procedimiento reproducible siguiendo la guía | RNF-07 |
| Mantenibilidad | Revisión y pruebas de cambios | Sin errores estáticos bloqueantes y con pruebas asociadas | RNF-05 y Definition of Done |

## 3.4. Procedimiento de aplicación

- **Preparación.** Se fijó la edición ISO/IEC 25010:2023, el alcance mínimo y la separación de ampliaciones.
- **Inventario.** Se identificaron funciones, grupos de datos, interfaces, requisitos y pruebas a partir del informe, el esquema y las rutas efectivamente presentes.
- **Medición de tamaño.** Se aplicó ponderación media conforme a la plantilla y se calcularon los catorce factores de ajuste con justificación individual.
- **Verificación.** Se examinaron métricas y bitácoras; se ejecutaron 29 pruebas anti-phishing, ESLint y la compilación de producción web.
- **Evaluación.** Cada característica se contrastó con evidencia y criterio, diferenciando V, MD, EE, P y NA.
- **Síntesis.** Se formularon desviaciones, acciones priorizadas y condiciones necesarias para una futura aceptación.

## 3.5. Reproducibilidad y protección de datos

Las rutas de evidencia se consignan en el anexo C. La bitácora se analizó de forma agregada para evitar reproducir identificadores, correos o contenido sensible innecesario. Las pruebas anti-phishing se ejecutaron con publicaciones a Elasticsearch y PostgreSQL desactivadas por su propio diseño. Las comprobaciones web no realizaron escaneos, explotación ni acceso a sistemas de terceros.

## 3.6. Limitaciones metodológicas

La copia de trabajo contiene cambios locales, por lo que el hash Git se utiliza como referencia y no como garantía de correspondencia binaria. No se ejecutó el recorrido Suricata → inferencia → alerta, ni pruebas de carga, recuperación, usabilidad o accesibilidad. La planilla de caja negra conserva 29 casos pendientes. La bitácora disponible cubre una muestra temporal breve y no acredita disponibilidad continua. Finalmente, NSL-KDD es un conjunto académico antiguo; sus resultados no demuestran desempeño en tráfico actual de DESMART ni de otra red productiva.

# 4. Aplicación de las planillas de Puntos de Función

## 4.1. Convención de conteo

Se reproduce la descomposición de la plantilla base con sus ponderaciones medias. El conteo es una **estimación temprana** porque no se dispone de un análisis DET/FTR/RET para determinar complejidad individual ni de una revisión IFPUG independiente. Cada proceso se cuenta una vez, agrupando operaciones que comparten propósito elemental y evitando contar botones, mensajes o columnas como funciones independientes.

El límite incluye los procesos implementados del prototipo y las ampliaciones documentadas. Las páginas informativas, el selector de demostración, componentes puramente visuales y elementos planificados sin operación observable no se contabilizan. Las siete tablas principales del esquema PostgreSQL se toman como grupos lógicos internos; las vistas activas no se duplican como archivos.

## 4.2. Dominios de información — planilla base 25

Tabla: Dominios de información de Punto de Función — planilla base 25
| Dominio de información | Descripción operativa aplicada |
| --- | --- |
| Entradas externas (EI) | Datos o controles que cruzan el límite y mantienen un archivo lógico o alteran el comportamiento del sistema |
| Salidas externas (EO) | Información que cruza el límite con cálculos, transformación, datos derivados o comportamiento adicional |
| Consultas externas (EQ) | Entrada y salida de recuperación sin cálculo derivado significativo ni mantenimiento de un archivo lógico |
| Archivos lógicos internos (ILF) | Grupos de datos relacionados, identificables por el usuario y mantenidos dentro del límite de SIC-ML |
| Archivos de interfaz externa (EIF) | Datos de referencia utilizados por SIC-ML, pero mantenidos fuera de su límite funcional |

Fuente metodológica: plantilla suministrada y Pressman (2010). La nomenclatura EI, EO, EQ, ILF y EIF se añade para evitar la ambigüedad de «entradas», «peticiones», «archivos» e «interfaces» del original.

## 4.3. Inventario funcional contado

Tabla: Inventario de procesos y datos considerados en el conteo
| Tipo | Elementos agrupados por proceso o grupo lógico | Cantidad |
| --- | --- | --- |
| EI | Autenticar; registrar cuenta; mantener usuarios y roles; registrar dispositivo; baja/restauración/baja física; recibir EVE JSON; clasificar y generar alerta; recibir y validar MQTT; analizar URL; analizar correo; crear alerta desde correo; auditar web; generar reporte | 13 |
| EO | Predicción con probabilidad/versión/latencia; alerta con severidad; indicadores y gráficos; veredicto de URL; análisis SPF/DKIM/DMARC y URLs; hallazgos web; reporte con totales; copia de seguridad | 8 |
| EQ | Usuarios; alertas y detalle; dispositivos; historial de escaneos; catálogo de modelos; salud del servicio ML; reportes; auditoría; salud de PostgreSQL | 9 |
| ILF | profiles; devices; alerts; scans; models; reports; audit_logs | 7 |
| EIF | NSL-KDD; eventos Suricata EVE JSON; artefactos ML y manifiesto; lista externa de dominios; correos y cabeceras recibidos | 5 |

### 4.3.1. Justificación de entradas externas

Las trece EI representan estímulos completos y no cada variante HTTP. El mantenimiento de usuarios agrupa creación, edición y administración dentro del mismo propósito elemental; la baja lógica, restauración y baja física se agrupan como mantenimiento del ciclo de vida. La recepción del evento se distingue de su clasificación porque RF-04/RF-05 y RF-06/RF-07 constituyen resultados de negocio diferenciados. El alta de una alerta desde un correo se conserva como operación idempotente específica.

### 4.3.2. Justificación de salidas y consultas

Las ocho EO contienen transformación o datos derivados: puntuación, severidad, agregados, autenticación de correo o empaquetado de respaldo. Las nueve EQ recuperan información sin añadir cálculo funcional sustancial. Los mensajes de validación y error no se contabilizan por separado, pues forman parte del proceso que los origina. Tampoco se duplica como EO el mismo contenido mostrado en pantalla y exportado cuando no cambia su lógica.

### 4.3.3. Justificación de datos e interfaces

Los ILF corresponden exactamente a `profiles`, `devices`, `alerts`, `scans`, `models`, `reports` y `audit_logs`, definidos en `sic-ml-web/lib/db/schema.ts` y en `postgres-local/001_sic_ml_local.sql`. Los roles enumerados y las vistas `v_*_active` no se suman como nuevos ILF. NSL-KDD, los artefactos del modelo y la lista de dominios son datos de referencia externos; EVE JSON y los correos representan información recibida desde fuentes fuera del mantenimiento de la aplicación.

## 4.4. Entradas para el cálculo — planilla base 26

Tabla: Entradas para el cálculo de funcionalidad — planilla base 26
| Parámetro de medición | Cantidad | Base de conteo |
| --- | --- | --- |
| Número de entradas de usuario (EI) | 13 | Inventario de procesos de mantenimiento, análisis e integración |
| Número de salidas de usuario (EO) | 8 | Resultados con transformación, agregación o derivación |
| Número de peticiones o consultas (EQ) | 9 | Recuperaciones independientes sin mantenimiento |
| Número de archivos lógicos internos (ILF) | 7 | Siete grupos mantenidos por SIC-ML |
| Número de interfaces externas (EIF) | 5 | Datos externos de referencia o intercambio |
| **Total de elementos** | **42** | Inventario sujeto a las convenciones declaradas |

El total de 42 elementos no equivale a 42 requisitos ni a 42 casos de prueba. Su función es alimentar la cuenta sin ajustar de la planilla siguiente.

## 4.5. Cuenta total sin ajustar — planilla base 27

Se adopta el factor **medio** para todos los elementos, siguiendo la instrucción de la plantilla. El resultado se calcula multiplicando cantidad × ponderación en cada fila.

Tabla: Cálculo de puntos de cuenta total — planilla base 27
| Parámetro | Cantidad | Simple | Medio | Complejo | Resultado con factor medio |
| --- | --- | --- | --- | --- | --- |
| Entradas de usuario (EI) | 13 | 3 | **4** | 6 | 13 × 4 = **52** |
| Salidas de usuario (EO) | 8 | 4 | **5** | 7 | 8 × 5 = **40** |
| Peticiones o consultas (EQ) | 9 | 3 | **4** | 6 | 9 × 4 = **36** |
| Archivos lógicos internos (ILF) | 7 | 7 | **10** | 15 | 7 × 10 = **70** |
| Interfaces externas (EIF) | 5 | 5 | **7** | 10 | 5 × 7 = **35** |
| **CUENTA TOTAL (CT o UFP)** | **42** | — | — | — | **52 + 40 + 36 + 70 + 35 = 233** |

Por tanto, la cuenta total sin ajustar es **CT = 233 PF**.

## 4.6. Ajuste de complejidad — planilla base 28

Cada factor se valora de 0 a 5: 0 sin influencia, 1 incidental, 2 moderado, 3 medio, 4 significativo y 5 esencial. La valoración refleja el prototipo y sus guías; no presupone alta disponibilidad ni implantación multiorganizacional.

Tabla: Cálculo de ajustes de complejidad del Punto de Función — planilla base 28
| N.º | Factor de ajuste | Valor | Justificación específica para SIC-ML |
| --- | --- | --- | --- |
| 1 | Copias de seguridad y recuperación fiables | 4 | Existe descarga administrativa de respaldo; la recuperación integral aún requiere prueba |
| 2 | Comunicación de datos | 5 | HTTP/JSON, PostgreSQL, Elasticsearch, MQTT y SMTP intervienen en la solución |
| 3 | Procesamiento distribuido | 4 | Web, inferencia, persistencia y servicios de laboratorio pueden ejecutarse separadamente |
| 4 | Rendimiento crítico | 4 | RNF-01 fija latencia de inferencia inferior a 5 s |
| 5 | Entorno operativo existente fuertemente utilizado | 2 | El laboratorio comparte recursos, pero no existe carga productiva verificada |
| 6 | Entrada de datos interactiva | 5 | Autenticación, administración, análisis, filtros y reportes son interactivos |
| 7 | Transacciones en múltiples pantallas u operaciones | 4 | Los recorridos combinan navegación, formularios, confirmación y detalle |
| 8 | Actualización interactiva de archivos maestros | 5 | Usuarios, alertas, dispositivos y otros registros se mantienen desde la aplicación |
| 9 | Entradas, salidas o consultas complejas | 4 | EVE JSON, características ML, correos y reportes exigen transformación y validación |
| 10 | Procesamiento interno complejo | 5 | Preprocesamiento, inferencia, puntuación, severidad y normalización son centrales |
| 11 | Código diseñado para reutilización | 4 | Existen bibliotecas, componentes, adaptadores y funciones compartidas |
| 12 | Conversión e instalación incluidas en el diseño | 3 | Hay scripts SQL, datos iniciales y guías; falta validación integral en entorno limpio |
| 13 | Múltiples instalaciones en diferentes organizaciones | 2 | La configuración es portable, pero no se implementa multiorganización |
| 14 | Facilidad de cambio y de uso | 4 | Modularidad, mensajes y roles facilitan cambios; usabilidad debe verificarse |
|  | **Sumatoria de factores de influencia, ΣFi** | **55** | Suma de los catorce valores; máximo posible: 70 |

La suma comprobada es **ΣFi = 55**.

## 4.7. Fórmulas y resultados

La plantilla emplea una base de ajuste de 0,85 y denomina «PF esperado» a una segunda expresión con base 1,00. Para reproducir fielmente esa planilla se obtiene:

```
Factor de ajuste de plantilla = 0,85 + 0,01 × ΣFi
                              = 0,85 + 0,01 × 55 = 1,40
PF (plantilla) = CT × 1,40 = 233 × 1,40 = 326,20 PF
PF (esperado de plantilla) = 233 × (1,00 + 0,01 × 55)
                           = 233 × 1,55 = 361,15
Índice de plantilla = 326,20 / 361,15 × 100 = 90,32 %
```

El análisis tradicional de Puntos de Función utiliza habitualmente **0,65** como constante de ajuste, no 0,85. Se presenta también ese cálculo de referencia para que la adaptación académica no se confunda con un conteo normalizado:

```
Factor de ajuste tradicional = 0,65 + 0,01 × 55 = 1,20
PF ajustado tradicional = 233 × 1,20 = 279,60 PF
```

Tabla: Comparación de resultados obtenidos con ambas convenciones
| Elemento | Fórmula | Resultado | Interpretación permitida |
| --- | --- | --- | --- |
| Cuenta sin ajustar | Suma de cantidad × peso medio | 233 PF | Tamaño funcional antes de factores generales |
| Ajuste de plantilla | 233 × (0,85 + 0,01 × 55) | **326,20 PF** | Reproducción de la planilla académica entregada |
| Ajuste tradicional | 233 × (0,65 + 0,01 × 55) | **279,60 PF** | Referencia técnica complementaria |
| Esperado de plantilla | 233 × (1,00 + 0,01 × 55) | 361,15 | Denominador propio de la plantilla |
| Índice de plantilla | 326,20 / 361,15 × 100 | **90,32 %** | Razón aritmética; no porcentaje de calidad ni de pruebas |

## 4.8. Escala heredada — planilla base 29

Tabla: Escala de Punto de Función incluida en la plantilla base 29
| Escala de la plantilla | Observación original | Resultado bajo 0,85 | Resultado bajo 0,65 |
| --- | --- | --- | --- |
| PF ≥ 300 | ÓPTIMO | **Se ubica aquí: 326,20** | No aplica a 279,60 |
| 200 < PF < 300 | BUENO | No aplica a 326,20 | **Se ubica aquí: 279,60** |
| 100 < PF < 200 | SUFICIENTE | No aplica | No aplica |
| PF < 100 | DEFICIENTE | No aplica | No aplica |

> **Interpretación obligatoria.** La escala anterior se conserva porque forma parte de la plantilla, pero no constituye una escala de aceptación ISO/IEC 25010 ni una medida válida de corrección. Que 326,20 sea mayor que 300 no permite concluir que el software sea «óptimo». La idoneidad funcional depende de requisitos satisfechos y resultados correctos, verificados mediante las pruebas de las secciones siguientes.

# 5. Evaluación según ISO/IEC 25010:2023

## 5.1. Idoneidad funcional

La aplicación presenta funciones para los recorridos especificados, pero la completitud y corrección del compromiso mínimo todavía no pueden aceptarse porque los casos CP-CU01, CP-CU02 y CP-CU07 a CP-CU10 permanecen pendientes en la planilla. Las 29 pruebas superadas de anti-phishing verifican solamente esa ampliación.

Tabla: Evaluación de idoneidad funcional
| Subcaracterística | Evidencia e indicador | Estado | Resultado y brecha |
| --- | --- | --- | --- |
| Completitud | RF-01 a RF-12, rutas web y 29 casos derivados de diez casos de uso | EE/P | Existe diseño e implementación; 0 de 29 casos de caja negra constan ejecutados |
| Corrección de ampliación | `python -m pytest phishing/tests -q` | **V** | 29 superadas, 0 fallidas, 1 advertencia; alcance exclusivo anti-phishing |
| Corrección IDS | F1 ataque oficial: RF 0,7442; MLP 0,8108; SVM 0,7353 | **MD** | Ningún modelo alcanza la meta experimental F1 ≥ 0,90 en KDDTest+ |
| Adecuación | Roles, alertas, trazabilidad y reportes responden al problema definido | EE/P | Coherencia documental; aceptación con usuarios y tareas UAB-01 pendiente |

## 5.2. Eficiencia de desempeño

RNF-01 exige latencia inferior a cinco segundos con media, mediana, p95 y tamaño de muestra. Los archivos de métricas contienen resultados predictivos, pero no ese resumen de latencia; por tanto, no se declara cumplimiento. La duración de pytest o de compilación tampoco sustituye una medición de inferencia.

Tabla: Evaluación de eficiencia de desempeño
| Subcaracterística | Medida y criterio | Estado | Resultado y acción requerida |
| --- | --- | --- | --- |
| Comportamiento temporal | Latencia por evento < 5 s; media, mediana y p95 | P | Sin muestra consolidada; ejecutar EXP-LAT-01 y CP-CU01-003 |
| Utilización de recursos | CPU, memoria, almacenamiento y red bajo carga conocida | P | No hay línea base; medir servicios web, PostgreSQL, ML y Elasticsearch |
| Capacidad | Eventos/s, solicitudes concurrentes y límites de archivos | EE/P | Existen límites de correo y URLs; falta ensayo de capacidad del sistema |
| Referencia técnica | Compilación de producción Next.js | V | Compilación correcta; no constituye prueba de rendimiento en ejecución |

## 5.3. Compatibilidad

El contrato `sicml.event.v1`, las API HTTP/JSON, PostgreSQL y las guías de servicios aportan una base de interoperabilidad. No obstante, la coexistencia bajo recursos compartidos y el flujo completo Suricata → ML → alerta necesitan evidencia dinámica.

Tabla: Evaluación de compatibilidad
| Subcaracterística | Evidencia e indicador | Estado | Resultado y brecha |
| --- | --- | --- | --- |
| Interoperabilidad | Esquema de evento, EVE JSON, API de inferencia y persistencia | EE | Contratos y adaptadores identificados en código y documentación |
| Integración extremo a extremo | CP-CU01-001: evento, predicción, alerta y dashboard | P | No consta ejecución; es una verificación prioritaria del núcleo |
| Coexistencia | Servicios locales con puertos y variables de entorno separados | EE/P | Configuración documentada; falta ensayo con consumo y fallos concurrentes |
| Intercambio anti-phishing | 29 pruebas de API y análisis de correo sin publicación externa | V | Interacción interna verificada en el alcance y condiciones de esas pruebas |

## 5.4. Capacidad de interacción

La interfaz ofrece navegación por roles, formularios, estados vacíos, confirmaciones y presentación de resultados. Esta evidencia estática debe complementarse con tareas representativas, observación de errores y revisión de inclusividad; no se dispone de participantes ni resultados UAB-01 registrados.

Tabla: Evaluación de capacidad de interacción
| Subcaracterísticas | Evidencia e indicador | Estado | Resultado y brecha |
| --- | --- | --- | --- |
| Reconocimiento, aprendibilidad y operabilidad | Menús por rol, etiquetas y recorridos de administrador/analista | EE/P | Interfaz implementada; aprendizaje y finalización sin ayuda pendientes |
| Protección frente a errores | Validación, confirmación de baja y cancelación | EE/P | Controles identificados; CP-CU05-002 y CP-CU08-002 pendientes |
| Autodescriptividad y asistencia | Mensajes, resúmenes de veredicto, guías técnicas | EE | Información disponible; falta evaluar comprensión por usuarios |
| Implicación e inclusividad | Diseño visual y componentes reutilizables | P | Sin evaluación de accesibilidad, teclado, contraste o diversidad de usuarios |
| Aceptación de tareas | UAB-01 para administrador y analista | P | Definir muestra justificada, registrar éxito, errores y necesidad de ayuda |

## 5.5. Fiabilidad

Existen mecanismos de validación, manejo controlado de errores, baja lógica y respaldo. Su presencia no demuestra disponibilidad ni recuperación efectiva. Las pruebas anti-phishing aportan evidencia positiva de ausencia de fallos dentro de ese conjunto, mientras los escenarios de interrupción del núcleo siguen pendientes.

Tabla: Evaluación de fiabilidad
| Subcaracterística | Evidencia e indicador | Estado | Resultado y brecha |
| --- | --- | --- | --- |
| Ausencia de fallos | 29 pruebas anti-phishing y compilación web | V | Ambas ejecuciones finalizaron sin fallos; cobertura limitada |
| Disponibilidad | Operación durante periodo especificado y salud de dependencias | P | No hay observación temporal ni objetivo de disponibilidad medido |
| Tolerancia a fallos | Modelo, broker, DNS, API o base de datos no disponibles | EE/P | Hay respuestas controladas; CP-CU01-002, CU02-003, CU03-003 y CU08-003 pendientes |
| Recuperabilidad | Respaldo administrativo, restauración y conservación del evento | EE/P | Mecanismos presentes; restauración integral y RTO/RPO no verificados |

## 5.6. Seguridad

El esquema RBAC diferencia administrador, analista y viewer; las contraseñas locales utilizan bcrypt mediante pgcrypto; y las rutas críticas incorporan controles de rol. La bitácora aporta evidencia real de responsabilidad, pero no prueba que todos los accesos indebidos estén bloqueados ni que las sesiones resistan ataques.

Tabla: Evaluación de seguridad
| Subcaracterística | Evidencia e indicador | Estado | Resultado y brecha |
| --- | --- | --- | --- |
| Autenticidad y confidencialidad | Sesión local, hash de contraseñas y credenciales no registradas en auditoría | EE/P | Diseño identificado; pruebas SEC-AUTH-01 y revisión de atributos de cookie pendientes |
| Resistencia y autorización | Middleware, `canAccess`, `canWrite` y `canHardDelete` | EE/P | RBAC presente; SEC-RBAC-01 y accesos directos por API pendientes |
| Responsabilidad | Bitácora con 50 registros: 30 login, 15 escaneos, 2 creaciones, 2 actualizaciones y 1 registro | **V** | Trazabilidad muestral comprobada; no cubre todas las acciones críticas |
| Integridad y no repudio | UUID, actor, entidad, fecha, detalles y baja lógica | EE | Existe vínculo de auditoría; integridad frente a alteración privilegiada no ensayada |
| Seguridad IoT | AES-128-CCM, HMAC-SHA256, nonce y anti-replay | EE/P | Controles documentados; CP-CU03 y CP-CU04 pendientes |

## 5.7. Mantenibilidad

El repositorio separa módulos y la aplicación organiza componentes, bibliotecas, rutas, esquema y scripts SQL. Las comprobaciones ejecutadas facilitan detectar regresiones, aunque no existe una suite equivalente para el núcleo web e IDS.

Tabla: Evaluación de mantenibilidad
| Subcaracterística | Evidencia e indicador | Estado | Resultado y brecha |
| --- | --- | --- | --- |
| Modularidad y reusabilidad | Módulos IDS/IoT/phishing/web; componentes y bibliotecas compartidas | EE | Estructura identificada y dependencias localizables |
| Analizabilidad | `npm run lint` | **V** | 0 errores y 1 advertencia por `auditLogsTable` sin uso; registrar corrección |
| Modificabilidad | Compilación `next build --turbopack` | **V** | Compilación, tipos y 27/27 páginas procesadas correctamente |
| Capacidad de prueba | pytest anti-phishing | **V** | 29 pruebas superadas; advertencia de deprecación Starlette/httpx |
| Cobertura del núcleo | Pruebas unitarias/API para RBAC, alertas, reportes e inferencia | P | No se halló suite web equivalente; ampliar pruebas y medir cobertura |

## 5.8. Flexibilidad

Las variables de entorno, contenedores, scripts SQL y guías favorecen adaptabilidad e instalabilidad. No se ha realizado una instalación limpia controlada ni pruebas de escalabilidad o sustitución de adaptadores.

Tabla: Evaluación de flexibilidad
| Subcaracterística | Evidencia e indicador | Estado | Resultado y brecha |
| --- | --- | --- | --- |
| Adaptabilidad | Configuración local, Docker y alternativas de implementación MLP | EE | Entornos previstos en documentación y código |
| Instalabilidad | `docs/LEVANTAR.md`, guía de despliegue y scripts 001–008 | EE/P | Procedimiento disponible; RNF-07 en entorno limpio pendiente |
| Escalabilidad | Crecimiento de eventos, usuarios y servicios | P | Sin prueba de volumen, particionado ni objetivo de escala |
| Reemplazabilidad | Adaptadores para inferencia, persistencia y servicios externos | EE/P | Separación parcial demostrable; sustitución controlada no ejecutada |

## 5.9. Protección (*safety*)

La característica se evalúa de manera proporcional al riesgo del prototipo. SIC-ML se limita a laboratorio autorizado, no incorpora exploits ni contención automática y mantiene revisión humana. Estas decisiones reducen consecuencias operativas, pero deben verificarse advertencias, datos de prueba y comportamiento ante servicios degradados.

Tabla: Evaluación de protección
| Subcaracterística | Evidencia e indicador | Estado | Resultado y brecha |
| --- | --- | --- | --- |
| Restricción operativa | Uso académico, recursos propios y exclusión de acciones ofensivas | EE | Restricción explícita en README, informe y guías |
| Identificación de riesgos | Registro de nueve riesgos técnicos y metodológicos | EE | Riesgos y respuestas documentados; requieren seguimiento |
| Seguridad a prueba de fallos | Sin bloqueo automático; errores deben conservar datos y evitar falsas alertas | EE/P | Diseño defensivo; escenarios CP-CU02-002/003 y CU06-002 pendientes |
| Advertencia de peligros | Probabilidad, severidad, limitaciones NSL-KDD y supervisión humana | EE/P | Mensajes y cautelas disponibles; comprensión por usuarios no verificada |
| Integración segura | Eventos normalizados, aislamiento de pruebas y publicación desactivable | EE/P | Controles presentes; integración completa en laboratorio pendiente |

# 6. Resultados consolidados

## 6.1. Desempeño predictivo en la prueba oficial NSL-KDD

La evidencia `nsl-kdd-red-neuronal/metrics.json` registra 22.544 registros del archivo oficial KDDTest+, separado de la selección y del ajuste de umbral. El modelo activo se eligió por F1 de validación, no por el resultado de esta prueba. Esta distinción evita seleccionar retrospectivamente el clasificador que mejor coincide con el conjunto reservado.

Tabla: Resultados de clasificación sobre KDDTest+ oficial
| Modelo | Accuracy | Precisión ataque | Recall ataque | F1 ataque | FPR | Matriz: TP; FN; FP; TN |
| --- | --- | --- | --- | --- | --- | --- |
| Random Forest | 0,7635 | 0,9683 | 0,6044 | **0,7442** | 0,0262 | 7.756; 5.077; 254; 9.457 |
| MLP | 0,8148 | 0,9686 | 0,6972 | **0,8108** | 0,0299 | 8.947; 3.886; 290; 9.421 |
| SVM lineal | 0,7483 | 0,9157 | 0,6144 | **0,7353** | 0,0748 | 7.884; 4.949; 726; 8.985 |

**Contraste con la meta:** los tres F1 son inferiores a 0,90; por tanto, el resultado es **MD —medido con desviación—**. MLP obtiene el mayor F1 oficial, pero Random Forest permanece como modelo seleccionado por validación. Cambiar la selección después de observar KDDTest+ comprometería su condición de prueba reservada.

Una ejecución anterior sobre una partición interna de 18.896 registros reportó para Random Forest accuracy 0,9991 y F1 0,9992. La diferencia frente a 0,7442 en la prueba oficial muestra por qué no debe generalizarse la cifra interna. Las causas deben investigarse mediante análisis de distribución, errores por clase y validación con datos más representativos, sin ajustar particiones para mejorar artificialmente el resultado.

## 6.2. Ejecuciones técnicas realizadas el 24/11/2026

Tabla: Registro de verificaciones técnicas y su alcance
| ID | Comando o fuente | Resultado | Estado y límite |
| --- | --- | --- | --- |
| EVT-01 | `.venv/bin/python -m pytest phishing/tests -q` | **29 superadas**, 0 fallidas, 1 advertencia; 68,86 s | V para anti-phishing; no ejecuta el núcleo IDS/administrativo |
| EVT-02 | `npm run lint` | **0 errores, 1 advertencia** por variable `auditLogsTable` sin uso | V para análisis estático; queda observación de limpieza |
| EVT-03 | `npm run build` | Next.js 15.5.28; compilación y tipos correctos; 27/27 páginas procesadas | V para construcción; no equivale a prueba funcional o de carga |
| EVT-04 | Planilla de caja negra | **29 PENDIENTE**, resultado obtenido sin registrar | P; no se calcula tasa de éxito funcional |
| EVT-05 | Bitácora del 16 al 18/11/2026 | 50 registros: 35 en profiles y 15 en scans | V para existencia de trazabilidad muestral |

La advertencia de pytest corresponde a deprecación del cliente de pruebas Starlette/httpx. La compilación también informó lentitud del sistema de archivos y la misma advertencia ESLint. Ninguna impidió finalizar; se mantienen como observaciones de mantenimiento.

## 6.3. Síntesis por característica

Tabla: Situación de las nueve características al cierre de la evaluación
| Característica | Situación sustentada | Decisión |
| --- | --- | --- |
| Idoneidad funcional | Funciones y pruebas automatizadas parciales; F1 oficial bajo meta y caja negra pendiente | **No aceptada globalmente** |
| Eficiencia de desempeño | Criterio definido, sin latencia ni recursos consolidados | **No evaluable todavía** |
| Compatibilidad | Contratos y adaptadores presentes; E2E y coexistencia pendientes | **Evidencia parcial** |
| Capacidad de interacción | Interfaz implementada; tareas e inclusividad sin evaluar | **Evidencia parcial** |
| Fiabilidad | Pruebas acotadas superadas; disponibilidad y recuperación pendientes | **Evidencia parcial** |
| Seguridad | RBAC, hash y 50 eventos de auditoría; resistencia y permisos API pendientes | **Evidencia parcial** |
| Mantenibilidad | Estructura modular, pytest, lint y build favorables; cobertura del núcleo insuficiente | **Favorable con brechas** |
| Flexibilidad | Guías y configuración disponibles; instalación limpia y escala pendientes | **Evidencia parcial** |
| Protección | Alcance defensivo y supervisión humana; escenarios de fallo pendientes | **Evidencia parcial** |

No procede calcular un «porcentaje ISO» agregado. La conclusión se concentra en requisitos no verificados y desviaciones concretas.

# 7. Brechas y plan de mejora

## 7.1. Registro priorizado

Tabla: Brechas, acciones y criterios de cierre
| ID | Prioridad | Brecha | Acción y evidencia de cierre |
| --- | --- | --- | --- |
| B-01 | Alta | 29 pruebas de caja negra pendientes | Ejecutar por caso de uso, registrar resultado y evidencia; 100 % de críticos superados |
| B-02 | Alta | Flujo EVE JSON → inferencia → alerta no verificado | Ejecutar E2E-IDS-01/02 y CP-CU01/02 con IDs, logs y persistencia vinculados |
| B-03 | Alta | F1 oficial inferior a 0,90 | Analizar errores y deriva; mejorar validación sin usar KDDTest+ para selección; nueva prueba independiente |
| B-04 | Alta | Ausencia de latencia media, mediana y p95 | Instrumentar EXP-LAT-01 con tamaño muestral, entorno y versión; contrastar con 5 s |
| B-05 | Alta | RBAC y autenticación sin ensayos dinámicos registrados | Probar roles y rutas directas, usuario inactivo y sesión; 100 % de accesos indebidos bloqueados |
| B-06 | Media | Recuperación y fallos externos no demostrados | Probar respaldo/restauración, ML caído, BD caída y reintentos sin pérdida silenciosa |
| B-07 | Media | Usabilidad e inclusividad no evaluadas | Ejecutar UAB-01 con muestra justificada; revisar teclado, contraste, etiquetas y errores |
| B-08 | Media | Instalación y escalabilidad no verificadas | Desplegar desde entorno limpio y ensayar volumen con recursos medidos |
| B-09 | Media | Cobertura automatizada desigual | Añadir pruebas web e IDS; reportar cobertura y casos de regresión junto a cada cambio |
| B-10 | Baja | Advertencias de mantenimiento | Eliminar variable sin uso y planificar actualización Starlette/httpx; repetir lint y pruebas |

## 7.2. Secuencia recomendada

- **Primero:** cerrar B-02 y B-05 para proteger el recorrido y los permisos del compromiso mínimo.
- **Después:** ejecutar B-01 y B-04, conservando resultados desfavorables y defectos como evidencia.
- **En paralelo controlado:** abordar B-03 con una partición de validación independiente; no optimizar sobre KDDTest+.
- **Antes de aceptación:** completar B-06, B-07 y B-08 en condiciones documentadas.
- **De forma continua:** mantener B-09 y B-10 dentro de la Definition of Done.

# 8. Conclusiones y recomendaciones

## 8.1. Conclusiones

La aplicación de la plantilla produjo una cuenta sin ajustar de **233 PF**, una sumatoria de factores **ΣFi = 55**, un valor de **326,20 PF** con la constante 0,85 de la plantilla y **279,60 PF** con la convención tradicional 0,65. El índice aritmético de la plantilla es **90,32 %**. Estos valores describen tamaño bajo supuestos declarados; no certifican funcionalidad ni justifican llamar «óptimo» al sistema.

SIC-ML presenta una base técnica verificable: arquitectura modular, contratos de integración, controles RBAC, trazabilidad muestral y guías. Las 29 pruebas anti-phishing superadas, el análisis estático sin errores y la compilación de producción constituyen resultados favorables y acotados. No sustituyen la evaluación funcional del módulo administrativo e IDS.

La meta F1 ≥ 0,90 **no se cumplió en KDDTest+**: Random Forest obtuvo 0,7442, MLP 0,8108 y SVM 0,7353. El mejor resultado interno no debe sustituir esta evidencia. Asimismo, la latencia < 5 s permanece sin evaluar por falta de media, mediana, p95 y tamaño muestral.

El estado global es **evaluación parcial con brechas de verificación**. Las características no reciben una puntuación agregada porque seguridad, fiabilidad, desempeño e idoneidad contienen criterios críticos pendientes o desviados. La principal fortaleza es la existencia de artefactos y controles revisables; la principal debilidad es la falta de evidencia dinámica integral.

## 8.2. Condiciones para una futura aceptación académica

La aceptación deberá sustentarse en: casos críticos superados y trazados; flujo IDS completo con alerta vinculada; controles de acceso verificados en interfaz y API; latencia y recursos medidos; fallos y recuperación ensayados; tareas de usuario documentadas; instalación limpia reproducible; y resultados ML informados sin sesgo de confirmación. Si F1 continúa por debajo de la meta, el proyecto debe reportar el incumplimiento y analizarlo, no modificar el criterio después de conocer los datos.

## 8.3. Recomendación final

Utilizar este documento como línea base y actualizar los anexos después de cada ejecución. Conservar identificadores, fecha, entorno, comando, versión, resultado observado y ubicación de la evidencia. Las ampliaciones solo deben incorporarse a la aceptación del compromiso mínimo cuando sus propias pruebas y riesgos estén cerrados.

# Anexo A. Trazabilidad de la planilla de caja negra

La siguiente relación reproduce los 29 casos del archivo `Pruebas_Caja_Negra_SIC-ML_Casos_de_Uso.xlsx`. «PENDIENTE» es el estado original al momento de la evaluación. La columna ISO indica la característica principal, sin excluir relaciones secundarias.

## A.1. Casos CP-CU01 a CP-CU05

Tabla: Trazabilidad de pruebas CP-CU01-001 a CP-CU05-003
| ID | Área y verificación resumida | Característica principal | Estado fuente |
| --- | --- | --- | --- |
| CP-CU01-001 | IDS: Suricata genera EVE JSON, clasificación y alerta visible | Idoneidad funcional / compatibilidad | PENDIENTE |
| CP-CU01-002 | IDS: modelo ML no disponible sin error fatal ni pérdida | Fiabilidad | PENDIENTE |
| CP-CU01-003 | IDS: inferencia superior a 5 s sin bloqueo | Eficiencia de desempeño | PENDIENTE |
| CP-CU02-001 | ML: clasificación con características completas y severidad | Idoneidad funcional | PENDIENTE |
| CP-CU02-002 | ML: características incompletas sin falsa alerta | Fiabilidad / protección | PENDIENTE |
| CP-CU02-003 | ML: error interno, registro y conservación del evento | Fiabilidad | PENDIENTE |
| CP-CU03-001 | IoT: cifrado, HMAC y publicación de payload | Seguridad | PENDIENTE |
| CP-CU03-002 | IoT: fallo de cifrado sin publicación en claro | Seguridad / fiabilidad | PENDIENTE |
| CP-CU03-003 | IoT: broker no disponible, reintento o encolado | Fiabilidad | PENDIENTE |
| CP-CU04-001 | IoT: HMAC correcto y nonce fresco | Seguridad | PENDIENTE |
| CP-CU04-002 | IoT: rechazo de HMAC inválido y registro | Seguridad | PENDIENTE |
| CP-CU04-003 | IoT: detección de nonce repetido y alerta crítica | Seguridad | PENDIENTE |
| CP-CU05-001 | Phishing: URL, ML, cabeceras y escaneo guardado | Idoneidad funcional | PENDIENTE |
| CP-CU05-002 | Phishing: URL mal formada y validación | Capacidad de interacción | PENDIENTE |
| CP-CU05-003 | Phishing: DNS no responde y degradación controlada | Fiabilidad | PENDIENTE |

Las pruebas EVT-01 no modifican estos estados: son una suite distinta, ejecutada sobre `phishing/tests`, y no constituyen por sí solas la ejecución manual/integral descrita en CP-CU05. Para cerrar CP-CU05 deben registrarse los datos, recorrido, resultado observado y evidencia exigidos por su propia planilla.

## A.2. Casos CP-CU06 a CP-CU10

Tabla: Trazabilidad de pruebas CP-CU06-001 a CP-CU10-002
| ID | Área y verificación resumida | Característica principal | Estado fuente |
| --- | --- | --- | --- |
| CP-CU06-001 | Web-Audit: objetivo de laboratorio, hallazgos y reporte | Idoneidad funcional | PENDIENTE |
| CP-CU06-002 | Web-Audit: objetivo inalcanzable sin hallazgos falsos | Fiabilidad / protección | PENDIENTE |
| CP-CU06-003 | Web-Audit: hallazgo crítico y alerta prioritaria | Idoneidad funcional | PENDIENTE |
| CP-CU07-001 | Dashboard: alertas activas, filtros y detalle | Capacidad de interacción | PENDIENTE |
| CP-CU07-002 | Dashboard: estado vacío comprensible y sin error | Capacidad de interacción | PENDIENTE |
| CP-CU07-003 | Dashboard: fallo de conexión, reintento y sesión | Fiabilidad | PENDIENTE |
| CP-CU08-001 | Alertas: baja lógica, auditoría y exclusión de activos | Idoneidad funcional / seguridad | PENDIENTE |
| CP-CU08-002 | Alertas: cancelación sin cambios ni auditoría nueva | Capacidad de interacción | PENDIENTE |
| CP-CU08-003 | Alertas: error de base de datos y rollback | Fiabilidad | PENDIENTE |
| CP-CU09-001 | Usuarios: alta, rol válido y auditoría; solo admin | Seguridad | PENDIENTE |
| CP-CU09-002 | Usuarios: protección del último administrador | Seguridad / fiabilidad | PENDIENTE |
| CP-CU09-003 | Usuarios: restauración de baja lógica | Fiabilidad | PENDIENTE |
| CP-CU10-001 | Reportes: hallazgos, severidad y recomendaciones exportables | Idoneidad funcional | PENDIENTE |
| CP-CU10-002 | Reportes: informe vacío explícito y sin error | Idoneidad funcional | PENDIENTE |

**Resumen de cobertura registrada:** 29 casos planificados; 29 pendientes; 0 con resultado obtenido documentado. Esta cifra describe la planilla suministrada y no afirma que todas las funciones fallen.

# Anexo B. Protocolo de evaluación complementario

Tabla: Casos predefinidos del informe y estado consolidado
| Código | Propósito | Evidencia requerida | Estado actual |
| --- | --- | --- | --- |
| EXP-ML-01 | Comparar tres algoritmos con particiones fijas | Semillas, configuración, métricas y matrices | MD: ejecución disponible; F1 oficial bajo meta |
| EXP-LAT-01 | Medir latencia de eventos | Media, mediana, p95, muestra y entorno | PENDIENTE |
| E2E-IDS-01 | Procesar evento EVE JSON válido | Evento, predicción, alerta e IDs vinculados | PENDIENTE |
| E2E-IDS-02 | Tratar JSON inválido o atributos ausentes | Respuesta y log sin pérdida silenciosa | PENDIENTE |
| SEC-RBAC-01 | Analista intenta administrar usuarios | Código HTTP y registro de denegación | PENDIENTE |
| SEC-AUTH-01 | Usuario inactivo o credenciales inválidas | Acceso denegado con mensaje genérico | PENDIENTE |
| ADM-ALR-01 | Cambio de estado y baja lógica | Historial, deleted_at y auditoría | PENDIENTE |
| ADM-REP-01 | Filtros con y sin resultados | Totales correctos o informe vacío | PENDIENTE |
| RES-SRV-01 | Modelo o Elasticsearch no disponible | Error visible, reintento y datos conservados | PENDIENTE |
| UAB-01 | Tareas de administrador y analista | Finalización, ayuda y errores por participante | PENDIENTE |

Cada repetición debe registrar fecha, copia de trabajo o versión, entorno, responsable, entrada, resultado esperado, resultado observado, desviación y ruta de evidencia. Los defectos deben clasificarse por severidad y repetirse después de la corrección.

# Anexo C. Inventario y custodia de evidencias

Tabla: Evidencias principales, huellas y finalidad
| Evidencia | SHA-256 abreviado | Finalidad |
| --- | --- | --- |
| APLICACIÓN DE LA 25010.docx | 0a4f239ab93e… | Plantilla conceptual y planillas 25–29 |
| Pruebas_Caja_Negra_SIC-ML_Casos_de_Uso.xlsx | dc56e4b389eb… | 29 casos y estados originales |
| auditoria-sicml-2026-11-18.xlsx | 8054c95a4e65… | Muestra agregada de 50 eventos de auditoría |
| nsl-kdd-red-neuronal/metrics.json | 61d6207b0346… | Prueba oficial, entorno, artefactos y limitaciones |
| nsl-kdd-entrenamiento/metrics.json | c9d246b29f47… | Resultados internos históricos de RF y SVM |

Tabla: Ubicación de comprobaciones y archivos técnicos
| Elemento | Ruta relativa al repositorio |
| --- | --- |
| Requisitos y plan de calidad | `docs/proyecto-grado/informe_mejorado/documento_fuente.md` |
| Esquema de siete grupos lógicos | `sic-ml-web/lib/db/schema.ts` y `sic-ml-web/postgres-local/001_sic_ml_local.sql` |
| Controles de rol | `sic-ml-web/lib/roles.ts`, `lib/current-role.ts` y `middleware.ts` |
| Contrato de evento | `dashboard/schemas/evento.schema.json` |
| Evidencia ML | `docs/evidencia/nsl-kdd-red-neuronal/` |
| Suite anti-phishing | `phishing/tests/` |
| Registro pytest | `docs/proyecto-grado/iso25010/evidencia/pytest_phishing_2026-11-24.txt` |
| Registro ESLint | `docs/proyecto-grado/iso25010/evidencia/eslint_web_2026-11-24.txt` |
| Registro de compilación | `docs/proyecto-grado/iso25010/evidencia/build_web_2026-11-24.log` |

Las huellas completas se conservan en `fuentes.json` junto al generador. Las rutas externas al repositorio se refieren a archivos suministrados por el usuario en `/home/adalit/Descargas`. No se incluyen secretos, contraseñas, correos personales ni identificadores individuales de la bitácora.

# Anexo D. Glosario y fórmulas

Tabla: Términos empleados en la evaluación
| Término | Definición operativa |
| --- | --- |
| CT / UFP | Cuenta total o Puntos de Función sin ajustar |
| EI / EO / EQ | Entrada externa, salida externa y consulta externa |
| ILF / EIF | Archivo lógico interno y archivo de interfaz externa |
| ΣFi | Suma de catorce factores generales de ajuste |
| TP / TN | Ataques y normales correctamente clasificados |
| FP / FN | Normales marcados como ataque y ataques clasificados como normales |
| Precisión | TP / (TP + FP) |
| Recall | TP / (TP + FN) |
| F1 | 2 × precisión × recall / (precisión + recall) |
| FPR | FP / (FP + TN) |
| p95 | Percentil 95 de latencia; 95 % de observaciones no supera ese valor |
| RBAC | Control de acceso basado en roles |
| EE / V / MD / P | Evidencia estática, verificado, medido con desviación y pendiente |

# Referencias

International Function Point Users Group. (2010). *Function Point Counting Practices Manual, Release 4.3.1*. IFPUG.

International Organization for Standardization. (2023). *ISO/IEC 25010:2023 Systems and software engineering — Systems and software Quality Requirements and Evaluation (SQuaRE) — Product quality model*. https://www.iso.org/standard/78176.html

International Organization for Standardization. (s. f.). *ISO/IEC 25040. Systems and software engineering — Systems and software Quality Requirements and Evaluation (SQuaRE) — Evaluation process*. Referencia conceptual del proceso de evaluación.

ISO 25000 Portal. (s. f.). *ISO/IEC 25010: Product quality model*. https://iso25000.com/index.php/en/iso-25000-standards/iso-25010

Pressman, R. S. (2010). *Ingeniería del software: un enfoque práctico* (7.ª ed.). McGraw-Hill.

Scarfone, K., & Mell, P. (2007). *Guide to Intrusion Detection and Prevention Systems (IDPS)*. NIST SP 800-94.

Sommer, R., & Paxson, V. (2010). Outside the closed world: On using machine learning for network intrusion detection. *IEEE Symposium on Security and Privacy*, 305–316.

Tavallaee, M., Bagheri, E., Lu, W., & Ghorbani, A. A. (2009). A detailed analysis of the KDD CUP 99 data set. *IEEE Symposium on Computational Intelligence for Security and Defense Applications*, 1–6.

**Documentos internos:** informe mejorado SIC-ML; README de IDS, IoT, anti-phishing, dashboard y auditoría web; guías de despliegue y levantamiento; Definition of Done; planillas y bitácoras identificadas en el anexo C.
