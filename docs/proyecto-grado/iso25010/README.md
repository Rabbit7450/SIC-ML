# Evaluación ISO/IEC 25010 de SIC-ML

## Entregables

- `SIC-ML_Aplicacion_ISO_IEC_25010.docx`: documento editable en A4.
- `SIC-ML_Aplicacion_ISO_IEC_25010.pdf`: versión de lectura con índices numerados.
- `documento_fuente.md`: contenido combinado de los archivos de `secciones/`.
- `fuentes.json`: huellas SHA-256 y datos utilizados en los cálculos.
- `reporte_validacion.json`: resultado de las comprobaciones documentales.

Las copias finales también se encuentran en `/home/adalit/Descargas`.

## Contenido

El documento conserva las planillas base 25–29 de Puntos de Función, actualiza el marco a las nueve características ISO/IEC 25010:2023, incorpora las 29 pruebas de caja negra y diferencia evidencia verificada, estática, desviada y pendiente. No afirma certificación ISO ni interpreta los Puntos de Función como porcentaje de calidad.

## Regeneración

Desde esta carpeta:

```bash
python3 compilar_iso25010.py
```

El proceso combina las doce secciones, valida las métricas y los 29 identificadores, genera DOCX/PDF, estabiliza los índices y copia los archivos finales a Descargas. Requiere `python-docx`, `openpyxl`, `pypdf` y LibreOffice.

## Evidencias técnicas

El 24/11/2026 se obtuvo:

- 29 pruebas anti-phishing superadas y una advertencia de deprecación.
- ESLint con 0 errores y una advertencia por variable no utilizada.
- Compilación Next.js correcta, con 27/27 páginas procesadas.

Estos resultados tienen alcance limitado y no sustituyen las 29 pruebas funcionales pendientes de la planilla original.
