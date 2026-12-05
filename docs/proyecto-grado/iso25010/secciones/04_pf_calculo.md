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
