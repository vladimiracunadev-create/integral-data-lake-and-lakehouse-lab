# Avisos de terceros

Inventario operativo revisado el **2026-12-30**. No sustituye los textos de licencia de cada proveedor.

## Dependencias de ejecución
Declaradas en [`pyproject.toml`](pyproject.toml) y descargadas al instalar; no se redistribuyen en este repositorio.

| Dependencia | Uso en el laboratorio | Licencia declarada por el proyecto |
|---|---|---|
| [PyArrow](https://arrow.apache.org/) | Contratos de esquema, escritura y lectura Parquet, particiones | Apache-2.0 |
| [openpyxl](https://openpyxl.readthedocs.io/) | Lectura del libro Excel del caso 05 | MIT |
| [pypdf](https://pypdf.readthedocs.io/) | Extracción de texto de PDF en el caso 18 | BSD-3-Clause |

SQLite se usa a través del módulo `sqlite3` de la biblioteca estándar de Python; SQLite es de dominio público.

## Dependencias opcionales
Los adaptadores de [`optional/`](optional/README.md) se instalan a demanda (`uv run --with …`) y no son requisito del laboratorio: `boto3`, `confluent-kafka`, `paho-mqtt`, `deltalake`, `duckdb`, `psycopg`, `fastavro`. Cada una conserva su licencia y sus condiciones; revísalas antes de usarlas. Ollama se invoca por HTTP local y lo provisiona el estudiante.

## Integración continua
Acciones oficiales de GitHub (`actions/checkout`, `actions/setup-python`), `astral-sh/setup-uv`, `markdownlint-cli2` (MIT) y `gitleaks` (MIT), descargadas al ejecutar los *workflows*.

## Estándares, formatos y productos citados
Se citan, sin redistribuirlos: Apache Parquet, Avro, ORC, Arrow, Kafka, Spark, Iceberg, Hudi, Delta Lake, Debezium, Airflow, OpenTelemetry, OPC UA, MQTT, OpenAPI, GeoJSON/GeoParquet, Dublin Core y la documentación de PostgreSQL, SQL Server, MySQL, Oracle, MongoDB, Elasticsearch, MinIO, AWS, Azure, Google Cloud, Databricks y Power BI. Su texto, especificaciones y marcas pertenecen a sus organizaciones.

## Datos
Todos los datos del repositorio son **sintéticos y generados por el proyecto**. No se incorporan datasets de terceros ni estadísticas oficiales. Ver [DATA_LICENSES.md](DATA_LICENSES.md).

El proyecto no relicencia material de terceros.
