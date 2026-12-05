# 4. Aplicación de las planillas de Puntos de Función

## 4.1. Convención de conteo

Se reproduce la descomposición de la plantilla base con sus ponderaciones medias. El conteo es una **estimación temprana** porque no se dispone de un análisis DET/FTR/RET para determinar complejidad individual ni de una revisión IFPUG independiente. Cada proceso se cuenta una vez, agrupando operaciones que comparten propósito elemental y evitando contar botones, mensajes o columnas como funciones independientes.

El límite incluye los procesos implementados del prototipo y las ampliaciones documentadas. Las páginas informativas, el selector de demostración, componentes puramente visuales y elementos planificados sin operación observable no se contabilizan. Las siete tablas principales del esquema PostgreSQL se toman como grupos lógicos internos; las vistas activas no se duplican como archivos.

## 4.2. Dominios de información — planilla base 25

Tabla: Dominios de información de Punto de Función — planilla base 25
| Dominio de información | Descripción operativa aplicada |
| --- | --- |
| Entradas externas (EI) | Datos o controles que cruzan el límite y mantienen un archivo lógico o alteran el comportamiento del sistema |
| Salidas externas (EO) | Información que cruza el límite con cálculos, transformación, datos derivados o comportamiento adicional |
| Consultas externas (EQ) | Entrada y salida de recuperación sin cálculo derivado significativo ni mantenimiento de un archivo lógico |
| Archivos lógicos internos (ILF) | Grupos de datos relacionados, identificables por el usuario y mantenidos dentro del límite de SIC-ML |
| Archivos de interfaz externa (EIF) | Datos de referencia utilizados por SIC-ML, pero mantenidos fuera de su límite funcional |

Fuente metodológica: plantilla suministrada y Pressman (2010). La nomenclatura EI, EO, EQ, ILF y EIF se añade para evitar la ambigüedad de «entradas», «peticiones», «archivos» e «interfaces» del original.

## 4.3. Inventario funcional contado

Tabla: Inventario de procesos y datos considerados en el conteo
| Tipo | Elementos agrupados por proceso o grupo lógico | Cantidad |
| --- | --- | --- |
| EI | Autenticar; registrar cuenta; mantener usuarios y roles; registrar dispositivo; baja/restauración/baja física; recibir EVE JSON; clasificar y generar alerta; recibir y validar MQTT; analizar URL; analizar correo; crear alerta desde correo; auditar web; generar reporte | 13 |
| EO | Predicción con probabilidad/versión/latencia; alerta con severidad; indicadores y gráficos; veredicto de URL; análisis SPF/DKIM/DMARC y URLs; hallazgos web; reporte con totales; copia de seguridad | 8 |
| EQ | Usuarios; alertas y detalle; dispositivos; historial de escaneos; catálogo de modelos; salud del servicio ML; reportes; auditoría; salud de PostgreSQL | 9 |
| ILF | profiles; devices; alerts; scans; models; reports; audit_logs | 7 |
| EIF | NSL-KDD; eventos Suricata EVE JSON; artefactos ML y manifiesto; lista externa de dominios; correos y cabeceras recibidos | 5 |

### 4.3.1. Justificación de entradas externas

Las trece EI representan estímulos completos y no cada variante HTTP. El mantenimiento de usuarios agrupa creación, edición y administración dentro del mismo propósito elemental; la baja lógica, restauración y baja física se agrupan como mantenimiento del ciclo de vida. La recepción del evento se distingue de su clasificación porque RF-04/RF-05 y RF-06/RF-07 constituyen resultados de negocio diferenciados. El alta de una alerta desde un correo se conserva como operación idempotente específica.

### 4.3.2. Justificación de salidas y consultas

Las ocho EO contienen transformación o datos derivados: puntuación, severidad, agregados, autenticación de correo o empaquetado de respaldo. Las nueve EQ recuperan información sin añadir cálculo funcional sustancial. Los mensajes de validación y error no se contabilizan por separado, pues forman parte del proceso que los origina. Tampoco se duplica como EO el mismo contenido mostrado en pantalla y exportado cuando no cambia su lógica.

### 4.3.3. Justificación de datos e interfaces

Los ILF corresponden exactamente a `profiles`, `devices`, `alerts`, `scans`, `models`, `reports` y `audit_logs`, definidos en `sic-ml-web/lib/db/schema.ts` y en `postgres-local/001_sic_ml_local.sql`. Los roles enumerados y las vistas `v_*_active` no se suman como nuevos ILF. NSL-KDD, los artefactos del modelo y la lista de dominios son datos de referencia externos; EVE JSON y los correos representan información recibida desde fuentes fuera del mantenimiento de la aplicación.

## 4.4. Entradas para el cálculo — planilla base 26

Tabla: Entradas para el cálculo de funcionalidad — planilla base 26
| Parámetro de medición | Cantidad | Base de conteo |
| --- | --- | --- |
| Número de entradas de usuario (EI) | 13 | Inventario de procesos de mantenimiento, análisis e integración |
| Número de salidas de usuario (EO) | 8 | Resultados con transformación, agregación o derivación |
| Número de peticiones o consultas (EQ) | 9 | Recuperaciones independientes sin mantenimiento |
| Número de archivos lógicos internos (ILF) | 7 | Siete grupos mantenidos por SIC-ML |
| Número de interfaces externas (EIF) | 5 | Datos externos de referencia o intercambio |
| **Total de elementos** | **42** | Inventario sujeto a las convenciones declaradas |

El total de 42 elementos no equivale a 42 requisitos ni a 42 casos de prueba. Su función es alimentar la cuenta sin ajustar de la planilla siguiente.
