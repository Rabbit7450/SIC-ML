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
