# Caso 05 — Excel y evolución de esquema — ficha técnica

> Documento generado desde [`scripts/contenido.py`](../../../scripts/contenido.py). No editar a mano. Familia: **Almacenamiento**.

El catálogo de rutas vive en una planilla que alguien mantiene a mano, y que ha cambiado de columnas entre versiones. Este caso enseña a absorber un cambio de esquema sin romper el consumidor ni perder el historial.

| Material | Dónde está |
|---|---|
| Recorrido del caso | [README](README.md) |
| Instancia DEMO | [demo.md](demo.md) |
| Instancia REAL | [real.md](real.md) |
| Esquema | [diagrams/05.svg](../../diagrams/05.svg) |
| Presentación | [`materiales/ppt/05-excel.pptx`](../../../materiales/ppt/05-excel.pptx) |
| Guía para novatos | [`materiales/pdf/05-excel.pdf`](../../../materiales/pdf/05-excel.pdf) |
| Simulación interactiva | [`materiales/simulaciones/05-excel.html`](../../../materiales/simulaciones/05-excel.html) |
| Código | [`lake_lab/pipeline.py`](../../../lake_lab/pipeline.py) |

## 1. Qué contiene este caso

- Por qué una planilla es una interfaz de datos aunque nadie la haya diseñado como tal.
- Cómo se mapea explícitamente cada versión de esquema a un contrato común.
- Diferencia entre un cambio compatible y uno que rompe.
- Por qué el tipo de una celda de planilla no es de fiar.
- Cómo se mantiene una dimensión vigente cuando llegan correcciones.

## 2. Cómo se implementa

| Paso | Qué hace |
|---|---|
| **Captura** | El libro `.xlsx` se conserva completo en Raw: es un binario, y se guarda como tal. |
| **Lectura** | openpyxl recorre las hojas; cada hoja declara su versión de esquema. |
| **Bronze** | Un registro por fila, anotando de qué hoja y de qué fila salió. |
| **Mapeo de versiones** | Un diccionario explícito traduce los nombres de columna de v1 y de v2 al contrato común; no hay adivinación por posición. |
| **Silver** | Se aplica el contrato único y se resuelve la vigencia: la última versión de cada ruta gana. |
| **Gold** | Dimensión de rutas vigente, lista para unirse con los hechos. |

## 3. Tecnologías

### Software empleado en el laboratorio

| Tecnología | Para qué sirve aquí |
|---|---|
| openpyxl | Leer `.xlsx` respetando hojas, tipos y celdas vacías. |
| PyArrow | Contrato común y Parquet. |
| Diccionario de mapeo en código | Traducción explícita y revisable entre versiones. |

### Hardware y dimensionamiento

openpyxl carga el libro en memoria: un archivo de 100 MB puede pedir varios cientos de MB. Para planillas muy grandes conviene el modo de sólo lectura o convertir a CSV antes.

### Tecnologías de producción equivalentes

| Tecnología | Cuándo se elige |
|---|---|
| Microsoft Graph API, Google Sheets API | Leer la planilla donde vive, con permisos y versionado. |
| Power Query, Data Factory | Ingesta con transformación visual cuando el mantenedor es de negocio. |
| dbt | Formalizar el mapeo de versiones como modelo versionado y probado. |
| Great Expectations, Soda | Validar el contrato de la planilla antes de dejarla entrar. |

## 4. Puesta en marcha

**Ejecutar**

```bash
uv run python -m lake_lab excel
```

Lee las dos versiones de hoja.

**Ver la dimensión**

```bash
uv run python -c "import pyarrow.parquet as p; print(p.read_table('lake/silver/routes/data.parquet').to_pylist())"
```

Rutas vigentes con el contrato común.

**Ver el rechazo**

```bash
cat lake/quarantine/excel/records.jsonl
```

La fila que no cumple el contrato.

## 5. Problemas conocidos y cómo se abordan

### El tipo de la celda miente

**Por qué ocurre.** Un código de ruta como `0012` se guarda como número y pierde el cero; una fecha se convierte en número de serie.

**Cómo se aborda.** Forzar texto en el contrato y normalizar explícitamente; nunca confiar en el tipo que devuelve la planilla.

### Alguien añade una columna en medio

**Por qué ocurre.** Un mapeo por posición desplaza todos los campos sin avisar.

**Cómo se aborda.** Mapear por nombre de columna y validar que estén todas las esperadas.

### Dos versiones conviven

**Por qué ocurre.** El proveedor manda v1 y v2 en el mismo libro, o a destiempo.

**Cómo se aborda.** Declarar la versión por hoja y mapear cada una a su contrato, como hace este caso.

### Celdas combinadas y filas de título

**Por qué ocurre.** La lectura automática toma encabezados como datos.

**Cómo se aborda.** Declarar la fila de encabezado y el rango; rechazar lo que no encaje.

### La planilla es la única fuente de verdad

**Por qué ocurre.** Alguien la edita, la mueve o la borra y el proceso se queda sin origen.

**Cómo se aborda.** Conservar cada captura en Raw con su hash: aunque desaparezca el original, el historial queda.

## 6. Tecnologías nuevas que afectan a este caso

| Tecnología | Qué aporta | Madurez |
|---|---|---|
| Catálogo con evolución de esquema | Iceberg y Delta admiten añadir, renombrar y reordenar columnas sin reescribir los datos. | Maduro; cambia por completo el coste de un cambio de esquema. |
| Registro de esquemas | El contrato se versiona en un servicio y la compatibilidad se comprueba antes de publicar. | Maduro en el mundo de eventos; en adopción sobre archivos. |
| Contratos como código en integración continua | El cambio de esquema se detecta en el *pull request*, no en producción. | En adopción. |

## 7. Migración a la nube

| Proveedor | Servicios equivalentes |
|---|---|
| AWS | S3 para el libro, Glue con evolución de esquema, Lake Formation para los permisos. |
| Azure | SharePoint o ADLS como origen, Data Factory para el mapeo, Purview para el catálogo. |
| Google Cloud | Drive o Cloud Storage, Dataflow para el mapeo, BigQuery con esquema flexible. |

### Pasos de migración

1. Leer la planilla por API en lugar de esperar un archivo adjunto.
2. Guardar cada captura con su hash y su versión de esquema detectada.
3. Materializar el mapeo de versiones como modelo versionado y probado.
4. Publicar Silver en un formato de tabla con evolución de esquema nativa.

### Qué vigilar

- Los permisos de la planilla suelen ser personales: si se va quien la mantiene, se corta la ingesta.
- Una planilla no tiene control de concurrencia: dos ediciones simultáneas se pisan.
- Conviene negociar el paso a un formato con contrato; la planilla debería ser el principio, no el final.

## 8. Qué está simulado

Nada: el libro Excel es real y openpyxl lo lee de verdad, con sus dos versiones de hoja.

## 9. DEMO funcional

```bash
uv run python -m lake_lab excel
```

Resultado esperado:

- 5 filas en Bronze
- 3 rutas vigentes en Silver
- 1 rechazada
- 1 actualización de versión aplicada

Simulación paso a paso en el navegador: [`materiales/simulaciones/05-excel.html`](../../../materiales/simulaciones/05-excel.html)

---

[← Ruta de casos](../../INDEX.md) · [Índice de materiales](../../../materiales/README.md) · [Estado honesto](../../../docs/ESTADO.md)
