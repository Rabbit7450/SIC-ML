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
