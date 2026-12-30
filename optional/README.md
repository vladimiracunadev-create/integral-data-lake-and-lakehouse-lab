# Instancias externas: conectores ejecutables (requieren infraestructura)

El núcleo DEMO y REAL local ya se ejecuta sin estos servicios. Los conectores de esta carpeta usan servicios reales si el estudiante los provisiona, pero **no se han ejecutado en este entorno** (no hay Docker ni servicios externos). No confundir un perfil local con la infraestructura distribuida. Usar entornos aislados, datos ficticios y credenciales efímeras. No apuntar a producción. Los conectores crean objetos/temas/archivos de aprendizaje; revisar y limpiar recursos y costos tras experimentar.

Instala solo las dependencias que utilizarás, por ejemplo:
```bash
uv run --with boto3 python optional/real_connectors.py s3 runs/real/silver/11/part.parquet
```

| Servicio real | Variables/condiciones | Comando |
|---|---|---|
| S3 o MinIO | S3_BUCKET precreado, S3_ENDPOINT para MinIO, credenciales estándar SDK AWS en entorno | `uv run --with boto3 python optional/real_connectors.py s3 runs/real/silver/11/part.parquet` |
| Kafka | KAFKA_BOOTSTRAP_SERVERS, broker de desarrollo autenticado/red aislada según configuración; permisos para crear tópico | `uv run --with confluent-kafka python optional/real_connectors.py kafka runs/real/bronze/11/records.jsonl` |
| MQTT | MQTT_HOST, MQTT_PORT, MQTT_USER/PASSWORD si procede, MQTT_TLS=1 para TLS | `uv run --with 'paho-mqtt>=2.2.0' python optional/real_connectors.py mqtt runs/real/bronze/11/records.jsonl` |
| Delta Lake | DELTA_PATH nuevo o destino generado | `uv run --with deltalake python optional/real_connectors.py delta runs/real/silver/07/part.parquet` |
| DuckDB | motor embebido | `uv run --with duckdb python optional/real_connectors.py duckdb runs/real/silver/11/part.parquet` |
| PostgreSQL | POSTGRES_DSN de laboratorio, permiso TEMP | `uv run --with 'psycopg[binary]' python optional/real_connectors.py postgres runs/real/silver/07/part.parquet` |
| Avro / ORC | fastavro + PyArrow | `uv run --with fastavro python optional/real_connectors.py formats runs/real/silver/07/part.parquet` |
| Ollama | Ollama activo en localhost, OLLAMA_MODEL descargado por el estudiante | `uv run python optional/real_connectors.py ollama runs/real/gold/19-retrieval.json` |

Los adaptadores son ejemplos mínimos; Kafka y MQTT sin configuración de seguridad avanzada deben correr exclusivamente en una red aislada. En Kafka se crea un tópico nuevo por ejecución, se verifica la recepción y se confirma offset; no se garantiza exactamente una vez. Los recursos quedan en el entorno para inspección. En Delta se demuestra historial y time travel, no se generalizan garantías multi-escritor. El ejercicio S3 confirma bytes por SHA-256 (no usa ETag como hash de contenido universal).

## CDC real: guía PostgreSQL + Debezium + Kafka

1. Provisiona un PostgreSQL de aprendizaje con replicación lógica habilitada y una publicación para una tabla sintética (no usar una tabla de producción). Crea un usuario de réplica con los privilegios mínimos.
2. Configura un broker Kafka y Kafka Connect con el conector Debezium PostgreSQL instalado; revisa la versión de los tres servicios y sus compatibilidades. Emplea autenticación/secretos gestionados.
3. Aplica `optional/cdc-source.sql` en una base de prueba. Completa el JSON de plantilla con tus valores mediante mecanismos seguros de configuración, verifica el código de respuesta del endpoint Connect y su estado.
4. Captura primero snapshot; en otra conexión ejecuta INSERT, UPDATE y DELETE después de estar operativo. Consume el tópico de datos, registra clave, operación, before/after, posición y metadata. Los tombstones y eventos de esquema requieren tratamiento.
5. Aplica el mismo patrón del caso 03: conserva la captura cruda, reconstruye por clave, valida el destino antes de confirmar posición. No reutilices una posición entre fuentes distintas. Repite el consumo y comprueba idempotencia.
6. Limpia publicación/slot/conector de prueba únicamente cuando hayas verificado que no se usa por otros procesos; los slots retienen WAL.

La configuración de conexión es una **plantilla que debe ajustarse al despliegue**, no una garantía de compatibilidad con todas las versiones de Debezium. No se incluye una imagen Docker con tags flotantes ni credenciales preconfiguradas.

## Power BI real (caso 16)
En Windows abre Power BI Desktop; conecta los CSV de salida fact y dim_route. Relación 1:N en route_id desde dimensión a hechos. Crea medidas DAX `Recaudación = SUM(fact[amount_clp])` y `Pagos = COUNTROWS(fact)`, ubicando nombres de tablas según la importación. Contrasta los totales con 16-kpis.csv; no se entrega un PBIX ni se ha abierto Power BI aquí.

## Otros perfiles de producción
- Spark/PySpark: leer particiones Parquet, aplicar esquema explícito, repartir por clave y escribir en staging antes de publicar.
- Flink / Spark Structured Streaming: event time, watermarks, estado y checkpoints; contrastar caso 04/11.
- Iceberg / Hudi: catálogo y commits, snapshot/time travel, compactación y mantenimiento; no intercambiar garantías con Delta sin verificar.
- Airflow / Dagster / Prefect: transformar dependencias de los casos en DAG, manejar retries y backfills; caso 15 solo reproduce semántica local.
- dbt: modelos staging, intermediate, marts y pruebas unique/not_null/relationships; materializaciones según motor.
- Trino / Athena / BigQuery / Snowflake / Redshift / Synapse: motor de consulta o almacén, configurar catálogo, credenciales, costo y política de acceso.
