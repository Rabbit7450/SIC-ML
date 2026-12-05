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
