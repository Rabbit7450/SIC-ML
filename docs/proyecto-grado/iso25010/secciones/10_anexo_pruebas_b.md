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
