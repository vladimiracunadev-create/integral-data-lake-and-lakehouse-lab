# Caso 01 — Archivo CSV — ficha técnica

> Documento generado desde [`scripts/contenido.py`](../../../scripts/contenido.py). No editar a mano. Familia: **Adquisición**.

Recaudación exporta un archivo delimitado con los pagos del día. Es el caso más común y el que enseña el recorrido completo con menos ruido: un archivo entra, se conserva íntegro, se interpreta, se valida y se agrega.

| Material | Dónde está |
|---|---|
| Recorrido del caso | [README](README.md) |
| Instancia DEMO | [demo.md](demo.md) |
| Instancia REAL | [real.md](real.md) |
| Esquema | [diagrams/01.svg](../../diagrams/01.svg) |
| Presentación | [`materiales/ppt/01-csv.pptx`](../../../materiales/ppt/01-csv.pptx) |
| Guía para novatos | [`materiales/pdf/01-csv.pdf`](../../../materiales/pdf/01-csv.pdf) |
| Simulación interactiva | [`materiales/simulaciones/01-csv.html`](../../../materiales/simulaciones/01-csv.html) |
| Código | [`lake_lab/pipeline.py`](../../../lake_lab/pipeline.py) |

## 1. Qué contiene este caso

- Por qué la extensión de un archivo orienta pero no garantiza su contenido.
- Qué es un contrato de datos y en qué se diferencia de un esquema.
- Cómo se demuestra que lo almacenado es exactamente lo recibido (SHA-256).
- Qué hacer con un duplicado y con un monto inválido: apartar, no descartar.
- Por qué Bronze guarda el número de fila y la ruta del archivo de origen.

## 2. Cómo se implementa

| Paso | Qué hace |
|---|---|
| **Captura** | Se leen los bytes del archivo tal cual, sin decodificar, y se calcula su SHA-256. |
| **Aterrizaje Raw** | Se copia a `raw/csv/sha256=<hash>/fare_payments.csv`: el hash en la ruta hace la captura autodescriptiva e idempotente. |
| **Bronze** | El parser `csv.DictReader` produce un registro por fila; cada uno se escribe en JSONL con origen, ruta y número de fila. |
| **Silver** | Se valida `payment_id` no vacío, `paid_at` como timestamp UTC y `amount_clp` entero positivo; lo válido va a Parquet con el contrato PyArrow. |
| **Cuarentena** | Las filas que fallan se escriben con su motivo en `quarantine/csv/records.jsonl`; el duplicado se detecta por clave lógica `payment_id`. |
| **Gold** | SQL agrega por día y ruta; se reconcilia el monto total contra la suma de las filas aceptadas. |

## 3. Tecnologías

### Software empleado en el laboratorio

| Tecnología | Para qué sirve aquí |
|---|---|
| Módulo `csv` de Python | Interpretar el delimitado respetando comillas y separadores. |
| `hashlib` (SHA-256) | Huella de contenido para probar integridad y evitar recapturas. |
| PyArrow | Declarar el contrato de tipos y escribir Parquet columnar. |
| SQLite | Consultar el resultado agregado sin instalar un motor aparte. |

### Hardware y dimensionamiento

Cualquier equipo con Python 3.10+. El caso cabe en memoria: un archivo de pocos MB y menos de 100 MB de RAM. En producción el límite deja de ser la CPU y pasa a ser la E/S de disco y de red.

### Tecnologías de producción equivalentes

| Tecnología | Cuándo se elige |
|---|---|
| SFTP / FTPS / rsync | Cuando el proveedor deja archivos en una carpeta acordada. |
| AWS Transfer Family, Azure Data Factory, Cloud Storage Transfer | Recepción gestionada con reintentos y auditoría. |
| Fivetran, Airbyte | Cuando hay decenas de proveedores y no se quiere mantener un parser por cada uno. |
| Apache Spark, Polars, DuckDB | Cuando el archivo deja de caber en memoria. |

## 4. Puesta en marcha

**Instalar**

```bash
uv sync
```

Descarga PyArrow, openpyxl y pypdf en un entorno aislado.

**Ejecutar el caso**

```bash
uv run python -m lake_lab csv
```

Escribe el recorrido completo bajo `lake/`.

**Ver lo rechazado**

```bash
cat lake/quarantine/csv/records.jsonl
```

Dos filas con su motivo.

**Leer el Silver**

```bash
uv run python -c "import pyarrow.parquet as p; print(p.read_table('lake/silver/fare_payments/data.parquet').to_pylist())"
```

Tres filas válidas con sus tipos.

## 5. Problemas conocidos y cómo se abordan

### El archivo llega con la codificación equivocada

**Por qué ocurre.** El proveedor exporta en Latin-1 y el consumidor asume UTF-8; los acentos se corrompen en silencio.

**Cómo se aborda.** Declarar la codificación en el contrato, validarla al leer y rechazar el lote entero antes que contaminar Bronze.

### Un campo contiene el propio delimitador

**Por qué ocurre.** Una dirección con coma parte la fila y desplaza todas las columnas siguientes.

**Cómo se aborda.** Usar un parser que respete comillas —nunca `split(',')`— y validar el número de columnas por fila.

### El mismo archivo se procesa dos veces

**Por qué ocurre.** Un reintento del proveedor o del orquestador reenvía el lote.

**Cómo se aborda.** Clave lógica (`payment_id`) y hash de contenido: si el SHA-256 ya existe en Raw, la captura no se repite.

### Los importes vienen como texto con separador de miles

**Por qué ocurre.** Exportaciones de planilla escriben `1.600` o `1,600` según la configuración regional.

**Cómo se aborda.** Normalizar en Bronze→Silver con una regla explícita y rechazar lo que no encaje, en lugar de adivinar.

### El esquema cambia sin aviso

**Por qué ocurre.** El proveedor añade o renombra una columna en su siguiente exportación.

**Cómo se aborda.** Validar contra el contrato y fallar ruidosamente; el caso 05 desarrolla la evolución de esquema.

## 6. Tecnologías nuevas que afectan a este caso

| Tecnología | Qué aporta | Madurez |
|---|---|---|
| Apache Arrow como formato en memoria | Evita serializar entre pasos y permite pasar datos entre Python, R y motores SQL sin copiarlos. | Maduro y en producción. |
| DuckDB sobre archivos | Consulta CSV y Parquet con SQL sin cargar un servidor ni ingestar previamente. | Maduro para analítica de un nodo. |
| Data contracts declarativos | El contrato deja de vivir en el código y pasa a un artefacto versionado que CI valida. | En adopción; la práctica se consolida, las herramientas aún compiten. |

## 7. Migración a la nube

| Proveedor | Servicios equivalentes |
|---|---|
| AWS | S3 para Raw, Glue o Lambda para el parseo, Athena para consultar. |
| Azure | ADLS Gen2 para Raw, Data Factory o Functions para el parseo, Synapse Serverless para consultar. |
| Google Cloud | Cloud Storage para Raw, Dataflow o Cloud Functions para el parseo, BigQuery para consultar. |

### Pasos de migración

1. Sustituir la escritura local de Raw por un cliente de object storage, conservando `sha256=` como prefijo de la clave.
2. Mover el parseo a una función sin servidor disparada por el evento de creación del objeto.
3. Escribir Silver como Parquet particionado por fecha en el mismo bucket.
4. Registrar la tabla en el catálogo (Glue, Purview, Dataplex) para consultarla con SQL.

### Qué vigilar

- El coste deja de ser el cómputo y pasa a ser el número de peticiones: muchos archivos pequeños salen caros.
- La consistencia de listado no es inmediata en todos los proveedores: no asumir que lo escrito aparece al instante.
- El cifrado en reposo y el control de acceso dejan de ser opcionales cuando el dato sale del portátil.

## 8. Qué está simulado

Nada relevante: el recorrido es auténtico de principio a fin, con archivo real, hash real, Parquet real y SQL real. Lo único sintético son los datos.

## 9. DEMO funcional

```bash
uv run python -m lake_lab csv
```

Resultado esperado:

- 5 registros en Bronze
- 3 registros válidos en Silver
- 2 rechazados: 1 duplicado y 1 monto inválido

Simulación paso a paso en el navegador: [`materiales/simulaciones/01-csv.html`](../../../materiales/simulaciones/01-csv.html)

---

[← Ruta de casos](../../INDEX.md) · [Índice de materiales](../../../materiales/README.md) · [Estado honesto](../../../docs/ESTADO.md)
