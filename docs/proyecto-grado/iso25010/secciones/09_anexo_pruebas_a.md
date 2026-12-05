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
