# 2. Marco conceptual

## 2.1. Calidad del producto software

ISO/IEC 25010:2023, dentro de la familia SQuaRE, proporciona un modelo para determinar qué propiedades del producto deben considerarse al evaluar su calidad. La calidad es el grado en que el sistema satisface necesidades explícitas e implícitas de las partes interesadas bajo condiciones especificadas. Por ello, una métrica aislada —accuracy, cantidad de funciones o una compilación exitosa— no basta para declarar calidad global.

La evaluación se apoya también en ISO/IEC 25040 como referencia del proceso: establecer requisitos de calidad, seleccionar medidas, obtener valores, compararlos con criterios y registrar conclusiones. «Verificado» exige ejecución con resultado; «evidencia estática» identifica soporte en código o documentos; y «pendiente» señala una verificación no ejecutada o no registrada.

## 2.2. Características del modelo ISO/IEC 25010:2023

Tabla: Características y subcaracterísticas del modelo de calidad de producto
| Característica | Definición aplicada a SIC-ML | Subcaracterísticas consideradas |
| --- | --- | --- |
| Idoneidad funcional | Funciones que cubren tareas y objetivos con resultados correctos y apropiados | Completitud, corrección y adecuación funcional |
| Eficiencia de desempeño | Respuesta, uso de recursos y capacidad durante inferencia, consultas y reportes | Comportamiento temporal, utilización de recursos y capacidad |
| Compatibilidad | Intercambio y operación compartida entre web, PostgreSQL, Suricata, ML, Elasticsearch, MQTT y correo | Coexistencia e interoperabilidad |
| Capacidad de interacción | Interacción de usuarios especificados para completar tareas en sus contextos de uso | Reconocimiento de adecuación, aprendibilidad, operabilidad, protección frente a errores, implicación, inclusividad, asistencia y autodescriptividad |
| Fiabilidad | Funcionamiento bajo condiciones y periodo especificados, incluso ante fallos y recuperación | Ausencia de fallos, disponibilidad, tolerancia a fallos y recuperabilidad |
| Seguridad | Protección de información y funciones, con acceso y uso atribuibles a actores autorizados | Confidencialidad, integridad, no repudio, responsabilidad, autenticidad y resistencia |
| Mantenibilidad | Efectividad y eficiencia para modificar, analizar y probar componentes sin introducir defectos | Modularidad, reusabilidad, analizabilidad, modificabilidad y capacidad de prueba |
| Flexibilidad | Adaptación del producto a entornos, requisitos y contextos cambiantes | Adaptabilidad, escalabilidad, instalabilidad y reemplazabilidad |
| Protección | Reducción de riesgos para personas, propiedad o entorno durante el uso del sistema | Restricción operativa, identificación de riesgos, seguridad a prueba de fallos, advertencia de peligros e integración segura |

La traducción de *safety* como **protección** evita confundirla con *security*, denominada **seguridad**. En SIC-ML la protección tiene alcance limitado: el prototipo no controla infraestructura crítica ni ejecuta respuesta automática, pero debe impedir pruebas no autorizadas, conservar supervisión humana y advertir el significado incierto de una predicción.

## 2.3. Correspondencia con la plantilla base

La plantilla entregada enumera seis características —funcionalidad, confiabilidad, usabilidad, eficiencia, mantenimiento y portabilidad— propias de una formulación anterior. El documento conserva esos conceptos como antecedente y los actualiza sin eliminar compatibilidad ni protección.

Tabla: Actualización conceptual de la plantilla al modelo 2023
| Concepto de la plantilla | Tratamiento en este documento |
| --- | --- |
| Funcionalidad | Idoneidad funcional; se distingue del tamaño obtenido mediante PF |
| Confiabilidad | Fiabilidad, con ausencia de fallos, disponibilidad, tolerancia y recuperabilidad |
| Usabilidad | Capacidad de interacción, denominación y alcance ampliados en la edición 2023 |
| Eficiencia | Eficiencia de desempeño, incluyendo tiempo, recursos y capacidad |
| Capacidad de mantenimiento | Mantenibilidad, con modularidad y capacidad de prueba además de modificación |
| Portabilidad | Flexibilidad, que incorpora adaptabilidad, escalabilidad, instalabilidad y reemplazabilidad |
| No incluida como característica independiente | Compatibilidad: coexistencia e interoperabilidad |
| Tratada parcialmente dentro de funciones defensivas | Seguridad como característica explícita del producto |
| No incluida | Protección (*safety*), evaluada según la aplicabilidad del prototipo |

## 2.4. Puntos de Función como medida complementaria

Los PF dimensionan funcionalidad desde la perspectiva del usuario mediante entradas externas, salidas externas, consultas, archivos lógicos internos e interfaces externas. Sirven para estimación y comparación de tamaño; no son una subcaracterística ISO/IEC 25010 ni una probabilidad de corrección. En consecuencia, el resultado de las planillas 25–29 se interpretará como **tamaño funcional estimado** y se contrastará por separado con pruebas de idoneidad funcional.
