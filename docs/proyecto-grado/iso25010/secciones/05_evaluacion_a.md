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
