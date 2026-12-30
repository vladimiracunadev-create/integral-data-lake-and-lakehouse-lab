# Data Lake Acquisition Lab — v0.1.0

Laboratorio integral de **obtención, ingestión, almacenamiento, depuración, integración y explotación de datos**, con un caso transversal de transporte público completamente ficticio.

> Objetivo: poder explicar y ejecutar el recorrido de un dato desde su sistema de origen y formato original hasta una consulta analítica. No memorizar una arquitectura sin comprender de dónde viene el dato, cómo llega y qué ocurre si falla.

## 1. Esquema maestro

![Esquema de obtención y procesamiento](docs/diagrams/00-overview.svg)

**Fuente → obtención → aterrizaje Raw → Bronze → validación y normalización → Silver → integración y consulta Gold.**

En este laboratorio Raw es un área de aterrizaje separada y Bronze contiene los registros interpretados con metadatos de procedencia. En otras arquitecturas Raw y Bronze pueden ser la misma capa: la nomenclatura no sustituye las responsabilidades.

## 2. Ruta de estudio
[Abrir galería de esquemas SVG (HTML offline)](docs/diagrams/index.html).

| Caso | Fuente, representación y llegada | Técnica de obtención | Problema que debe dominar |
|---|---|---|---|
| [01](docs/01-csv.md) | CSV / archivo delimitado | Batch de archivos | Validación de tipos, duplicados, trazabilidad |
| [02](docs/02-api.md) | API / JSON paginado, HTTP | Pull y cursor de página | Paginación, límites, repetición y reintentos |
| [03](docs/03-cdc.md) | SQLite / tablas relacionales | Incremental mediante registro de cambios | INSERT, UPDATE, DELETE, checkpoint |
| [04](docs/04-stream.md) | JSONL / eventos | Stream simulado, registro de eventos | Tiempo de evento, duplicados, watermark y tardíos |
| [05](docs/05-excel.md) | Excel / libro con hojas | Batch, múltiples versiones del esquema | Evolución de esquema, tipos y actualización |
| [06](docs/06-gold.md) | Parquet y SQL / varias fuentes | Integración y consumo | Grano, joins, agregación y calidad de referencia |

Antes de iniciar, estudiar [fundamentos y matriz de adquisición](docs/00-fundamentos.md). Después, resolver [desafíos de consolidación](docs/07-desafios.md), revisar [soluciones y autoevaluación](docs/08-soluciones.md) y explorar [diseño para producción](docs/09-produccion.md).

## 3. Ejecutar localmente

Se requiere Python 3.10+ y las dependencias PyArrow y openpyxl. Se recomienda **uv**. No hace falta una cuenta cloud, Docker ni ningún servidor externo.

```bash
uv sync
uv run python -m lake_lab all
uv run python -m unittest discover -s tests -v
```

Alternativa: crear previamente un entorno Python e instalar las dependencias declaradas en `pyproject.toml`.

Cada caso también puede ejecutarse por separado:

```bash
uv run python -m lake_lab csv
uv run python -m lake_lab api
uv run python -m lake_lab cdc --cdc-limit 2 --output lake_incremental
uv run python -m lake_lab cdc --output lake_incremental
uv run python -m lake_lab stream
uv run python -m lake_lab excel
uv run python -m lake_lab gold
```

La API funciona offline con fixtures. Para probar HTTP real local, en una terminal ejecutar:

```bash
uv run python -m http.server 8765 --bind 127.0.0.1 --directory data/api
```

En otra:
```bash
uv run python -m lake_lab api --api-base http://127.0.0.1:8765/
```

## 4. Ver resultados

Se crea automáticamente el directorio `lake/`:

```text
lake/
  raw/{fuente}/sha256=<hash>/{archivo original}
  bronze/{fuente}/records.jsonl
  silver/{tabla}/data.parquet
  quarantine/{fuente}/records.jsonl
  late/stream/records.jsonl
  control/cdc_checkpoint.json
  source_simulation/cards.sqlite
  gold/analytics.sqlite
  gold/daily_route_metrics.csv
  audit/{fuente}.json
```

Ejemplo de inspección sin instalar un cliente SQL adicional:

```bash
uv run python -c "import pyarrow.parquet as p; print(p.read_table('lake/silver/fare_payments/data.parquet').to_pylist())"
uv run python -c "import sqlite3; c=sqlite3.connect('lake/gold/analytics.sqlite'); print(c.execute('SELECT * FROM daily_route_metrics').fetchall())"
```

## 5. Resultado esperado con los fixtures originales

| Fuente | Bronze | Silver | Rechazados | Otros |
|---|---:|---:|---:|---|
| CSV | 5 | 3 | 2 | 1 duplicado, 1 monto inválido |
| API | 4 | 3 | 1 | 2 páginas |
| CDC | 5 cambios | 2 tarjetas vigentes | 0 | checkpoint 5; actualización y eliminación |
| Stream | 6 | 3 | 2 | 1 tardío separado |
| Excel | 5 | 3 rutas vigentes | 1 | 1 actualización de versión |

Gold: R01 = 2 pagos, $1.600 CLP, 2 observaciones y ocupación media 25; R02 = 1 pago, $750 CLP, 1 observación y ocupación media 12. Un pago referencia una tarjeta no vigente (no se elimina el hecho histórico). Se muestran solo días y rutas con hechos.

## 6. Qué incluye y qué no

- Datos sintéticos, código comentado, esquemas visuales SVG, contratos Arrow, consultas SQL y pruebas unitarias reproducibles.
- Raw conserva los bytes de CSV, JSON, JSONL y Excel; CDC conserva las extracciones del diario de cambios, no el archivo binario original SQLite.
- Esto es una implementación local educativa. No implementa captura CDC nativa del WAL, un broker real, una plataforma distribuida ni transacciones multiarchivo. El stream es una reproducción secuencial y Gold usa SQLite, no un almacén cloud.
- Los archivos Silver son snapshots, no tablas de almacenamiento transaccional Delta/Iceberg/Hudi. La documentación explica cómo evolucionar.
- Todas las fechas de ejemplo se expresan en UTC; para reporting chileno, decidir la zona de negocio (America/Santiago) y aplicarla antes de agrupar por fecha.

Licencia: MIT.
