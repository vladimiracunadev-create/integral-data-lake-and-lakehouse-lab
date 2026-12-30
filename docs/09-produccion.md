# 09 — De laboratorio local a arquitectura productiva

![Arquitectura de referencia](diagrams/07-production.svg)

| Responsabilidad | Laboratorio | Opciones productivas según requisitos |
|---|---|---|
| Transferencia batch | lectura local | SFTP, transferencia gestionada, carga objetos |
| API | fixtures/http.server local | cliente con autenticación, retries, paginación y cuotas |
| CDC | SQLite + triggers | conectores CDC de log y replicación |
| Eventos | JSONL en orden de llegada | broker, consumidor, offsets y gestión de estado |
| Almacenamiento | carpetas locales | almacenamiento de objetos compatible con S3, Azure Blob, GCS, etc. |
| Procesamiento | Python + Arrow | motores SQL/distribuidos o procesamiento batch/stream |
| Tabla analítica | Parquet + SQLite | lakehouse con catálogo y formatos transaccionales; DWH si corresponde |
| Orquestación | CLI | DAG con dependencias, backfill, idempotencia, alertas |
| Calidad | contratos y cuarentena | reglas monitorizadas, umbrales, linaje, reconciliación |
| Seguridad | datos ficticios | IAM por roles, cifrado, secretos gestionados, minimización, retención |
| Consumo | SQL/CSV | BI, APIs, notebooks y modelos ML |

Ejemplo de particionamiento (no implementado en el snapshot local):
```text
raw/source=csv/entity=fare_payments/ingestion_date=2026-12-30/batch_id=001/original.csv
silver/fare_payments/event_date=2026-12-30/region=RM/part-000.parquet
gold/daily_route_metrics/day=2026-12-30/part-000.parquet
```

Elegir particiones por patrones de consulta y volumen; evitar alta cardinalidad y demasiados archivos pequeños. Un catálogo debe registrar nombre, contrato, responsable, clasificación, dependencias, retención y forma de actualización. Un lake sin gobierno no garantiza datos utilizables.

**Límites explícitos:** el laboratorio tiene un solo escritor, snapshots Silver sobrescritos y atomicidad a nivel de archivo. No garantiza commit atómico entre capas. Los archivos perdidos o reordenados, cargas concurrentes, evolución de esquema compleja, CDC real y eventos exactamente una vez requieren mecanismos adicionales. En un entorno distribuido, priorizar escritura transaccional o manifests, protección de checkpoints, control de concurrencia y reejecución verificable.
