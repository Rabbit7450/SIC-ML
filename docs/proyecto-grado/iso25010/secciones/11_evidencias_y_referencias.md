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
