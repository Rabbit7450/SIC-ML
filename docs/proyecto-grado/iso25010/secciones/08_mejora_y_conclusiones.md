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
