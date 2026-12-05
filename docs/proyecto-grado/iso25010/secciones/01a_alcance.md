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
