# Mapa de modalidades y tecnologías

No existe una lista finita de todas las herramientas; este inventario organiza las familias principales por responsabilidad, con alternativas y selección razonada. **Local** = implementado en la ruta base; **externo** = adaptador o guía de práctica; **referencia** = investigar/implantar según necesidades, no instalado.

| Familia / modalidad | Tecnologías y representaciones | Caso | Nivel |
|---|---|---:|---|
| Archivos manuales, exportaciones, drop folders | CSV, TSV, XLSX, TXT, fixed width; SFTP, FTPS, rsync | 01,05,08 | Local + referencia |
| Integración sistema empresarial | ERP SAP/Odoo/Dynamics, CRM Salesforce/HubSpot, SaaS connectors Fivetran/Airbyte | 07 | Local SQL/JSON + referencia |
| APIs pull | REST, HTTP, JSON, XML, paginación cursor/offset, OpenAPI | 02,09 | Local HTTP |
| APIs alternativas | GraphQL, OData, SOAP/WSDL | 09 | Fixtures de contrato |
| Push / webhooks | POST firmado, eventos, polling vs suscripción | 09 | Local HTTP |
| RDBMS | PostgreSQL, SQL Server, MySQL, Oracle, SQLite; JDBC/ODBC | 03,07,10 | SQLite + adaptador PostgreSQL |
| Captura de cambios | Debezium, SQL Server CDC, WAL PostgreSQL, binlog MySQL, log-based o trigger-based | 03 | Trigger local + guía Debezium |
| NoSQL y documentos | MongoDB, Couchbase, DynamoDB, Cassandra, Elasticsearch: export/stream/scan | 07,18 | JSON anidado local; motores referencia |
| Mensajería | Kafka, Pulsar, RabbitMQ, NATS, Redis Streams, AWS Kinesis, Azure Event Hubs, Pub/Sub | 04,11 | Cola local + Kafka externo |
| IoT y telemetría | MQTT/Mosquitto, HTTP, AMQP, OPC UA, gateways; series de tiempo | 11 | Cola local + MQTT externo |
| Logs, métricas y trazas | syslog, OpenTelemetry, Fluent Bit, Logstash, Prometheus, Grafana, Loki, OpenSearch | 22 | JSONL local + referencia |
| No estructurados | PDF, DOCX, texto, imágenes, audio/video; OCR Tesseract, extracción y multimedia | 18,19 | PDF/TXT local; resto referencia |
| Geoespacial | GeoJSON, GeoParquet, SHP, GeoTIFF, WFS/WMS, PostGIS, GDAL | 20 | GeoJSON local |
| Datos web autorizados | HTML/DOM, RSS/Atom, API oficial, crawlers con límites y permisos; evitar scraping cuando API oficial exista | 02,09 | Referencia |
| Ficheros y formatos binarios | ZIP/GZIP, JSONL, Parquet, Avro, ORC, Protobuf, MessagePack, Arrow, XML | 08,12 | Varios local + Avro/ORC opcional |
| Object storage / file system | FS, NFS, HDFS, S3, MinIO, Azure Blob/ADLS, Google Cloud Storage | 12 | FS local + S3 adaptador |
| Catálogo / tabla lakehouse | Delta Lake, Apache Iceberg, Apache Hudi; Hive Metastore, Unity Catalog, Polaris, Nessie | 13,14 | Manifest local; Delta opcional |
| Transformación local | Python, SQL, pandas, Polars, Apache Arrow, PyArrow, R, DuckDB | 01–23 | Python/Arrow/SQL local; DuckDB opcional |
| Distribuido batch | Apache Spark, Hadoop MapReduce, Databricks, AWS Glue, Dataflow | 12,13 | Referencia |
| Procesamiento streaming | Flink, Kafka Streams, Spark Structured Streaming, Beam | 04,11 | Simulación local, referencia |
| ETL/ELT y transformación SQL | dbt, Pentaho, SSIS, Talend, NiFi, Data Factory, Airbyte | 06,15,16 | Python/SQL local |
| Orquestación | Airflow, Prefect, Dagster, Argo, Step Functions, n8n | 15 | DAG local |
| Lake/DWH/consulta federada | DuckDB, Trino, Presto, Athena, BigQuery, Snowflake, Redshift, Synapse, PostgreSQL | 16 | SQLite local; DuckDB/Postgres opcional |
| Modelado analítico | Kimball estrella/copo, Inmon, Data Vault, OBT, SCD, marts | 16,23 | Estrella local; otros referencia |
| BI / semántica | Power BI/DAX, Tableau, Looker, Metabase, Superset | 16 | CSV compatibles y guía Power BI |
| Calidad | Great Expectations, Soda, dbt tests, Deequ, reglas de contrato | 14 | Reglas locales |
| Catálogo y linaje | OpenMetadata, DataHub, Purview, AWS Glue Catalog, OpenLineage, Marquez | 14 | Catálogo/linaje local |
| Seguridad | IAM/RBAC/ABAC, TLS, KMS, Vault, políticas de retención y DLP | 14 | HMAC y política simulada |
| Observabilidad | OpenTelemetry, Prometheus, Grafana, logs, alertas y costos | 22 | SLI local |
| IA / ML | scikit-learn, MLflow, PyTorch, TensorFlow, feature stores Feast, notebooks | 17 | OLS local |
| RAG / IA generativa | Ollama, embeddings, pgvector, Qdrant, Milvus, Weaviate, FAISS | 19 | Recuperación extractiva local; Ollama opcional |
| Consumo y reverse ETL | API REST/FastAPI, data sharing, CRM upsert, CDC saliente, serving SQL | 21 | SQLite + HTTP local |
| Arquitecturas organizacionales | Medallion, Data Mesh, Data Fabric, Lambda, Kappa, hub-and-spoke | 23 | Referencia con comparación |

## Elegir con criterios y no por popularidad
Comparar latencia requerida, volumen, diversidad de fuentes, consistencia, capacidad de replay, costo, capacidad del equipo, seguridad y portabilidad. Una tecnología puede cubrir varias responsabilidades, pero no elimina la necesidad de decidir contratos y granularidad. Los programas cloud y nombres pueden evolucionar: revisar compatibilidad y documentación de las versiones elegidas antes de un despliegue.
