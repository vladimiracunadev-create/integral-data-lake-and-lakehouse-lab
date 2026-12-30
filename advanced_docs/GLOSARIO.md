# Glosario de ingeniería y arquitectura de datos

| Término | Definición práctica |
|---|---|
| Dataset / data asset | Unidad de datos con finalidad y responsable; no necesariamente un archivo único. |
| Data product | Datos ofrecidos con contrato, calidad, propósito y condiciones de consumo. |
| Fuente / sink | Sistema productor y destino receptor. |
| OLTP / OLAP | Transacciones operacionales vs consultas analíticas/agregaciones. |
| Structured / semi-structured / unstructured | Datos tabulares, representación con jerarquía variable, contenido libre o binario. |
| Schema / data contract | Estructura y tipos frente al acuerdo de compatibilidad, semántica, calidad y responsabilidad. |
| MIME / extensión | Tipo de representación declarado vs sufijo del nombre; ninguno sustituye validación. |
| Batch / micro-batch / stream | Lotes acotados, lotes pequeños frecuentes, flujo continuo. |
| Push / pull | Productor envía vs consumidor solicita. |
| Full load / incremental / snapshot | Carga completa, cambios desde posición, imagen del estado en un instante. |
| CDC | Captura de cambios (inserción, modificación, eliminación). |
| WAL / binlog / log position | Registros durables de cambios de motores y marcador de avance. |
| Tombstone | Evento/marcador que representa eliminación según contrato del sistema. |
| Cursor / offset / checkpoint | Posición de lectura o marcador durable que permite continuar; significados dependen del origen. |
| Watermark | Estimación de avance en tiempo de evento; no es lo mismo que cursor incremental SQL. |
| Event time / ingestion time / processing time | Instante del hecho, llegada y tratamiento. |
| Late data / out of order | Dato que llega después del umbral o fuera de orden esperado. |
| Replay / backfill | Reprocesar lo capturado / recuperar un intervalo histórico faltante. |
| Idempotencia | Repetir una operación no produce efectos adicionales no deseados. |
| At-most-once / at-least-once / exactly-once | Garantías de entrega/procesamiento dependientes de sistema completo; no son etiquetas automáticas. |
| Deduplicación | Identificar una repetición por clave técnica o de negocio, no solo hash del archivo. |
| Hash / checksum | Huella para detectar cambios e identificar capturas; no reemplaza autenticación. |
| ETL / ELT | Transformar antes de cargar en destino final vs cargar primero y transformar en destino. |
| Raw / landing | Entrada original o captura preservada. |
| Bronze / Silver / Gold | Interpretación mínima, preparación confiable, productos de negocio. Pueden adaptarse a la arquitectura. |
| Data lake / warehouse / lakehouse | Repositorio heterogéneo, sistema analítico estructurado, gestión de tablas/capacidades de warehouse sobre lake. |
| Staging / intermediate / mart | Áreas de paso, transformaciones intermedias y productos analíticos orientados a dominios. |
| Object store / bucket / key | Servicio de objetos, contenedor y nombre lógico del objeto. |
| Partition / cluster / index | Estrategias de organización y acceso; no equivalentes. |
| Row-oriented / columnar | Datos organizados por registros o columnas; diferentes patrones de acceso. |
| Parquet / ORC / Avro | Formatos de almacenamiento; Parquet/ORC columnares, Avro orientado a registros. |
| Compression / compaction | Reducir tamaño de bytes / combinar archivos pequeños y reorganizar tablas. |
| Table format / manifest / snapshot | Capa de metadatos de tablas sobre archivos; inventario y versión de vista consistente. |
| ACID | Atomicidad, consistencia, aislamiento, durabilidad; evaluar implementación real. |
| Time travel / rollback | Consultar una versión previa / revertir estado de tabla según garantías. |
| Schema evolution / drift | Cambio controlado de contrato / cambio inesperado de fuente. |
| Schema registry | Gestión y versionado de contratos de mensajes. |
| Null / missing / zero | Ausencia explícita, campo no enviado, valor numérico cero; no son equivalentes. |
| Quality rule / quarantine / reject | Regla de aceptación, área de revisión y registro no aceptado. |
| Completeness / validity / uniqueness / accuracy | Completitud, validez, unicidad, exactitud; medir cada una por separado. |
| Grain | Qué representa exactamente cada fila; define join y agregación correctos. |
| Natural key / surrogate key | Clave de negocio vs identificador técnico generado. |
| Fact / dimension | Hechos medibles y contexto descriptivo. |
| Star / snowflake schema | Dimensiones conectadas a hechos / dimensiones normalizadas adicionales. |
| SCD 1 / SCD 2 | Sobrescritura del atributo vigente / historial con rangos de vigencia. |
| Data Vault | Modelado por hubs, links y satélites orientado a trazabilidad e integración histórica. |
| Semantic layer / KPI / measure | Capa de definiciones, indicador y cálculo reproducible. |
| Federated query / virtualization | Consultar datos en varios orígenes sin necesariamente copiar todos. |
| Data mesh | Responsabilidad por dominios y productos con políticas federadas. |
| Data fabric | Integración de datos y metadatos con capacidades de automatización y acceso. |
| Lambda / Kappa | Arquitectura batch+speed frente a flujo de eventos/replay central; no equivalen a función cloud. |
| Metadata / catalog / lineage | Descripción, inventario descubrible, relación origen-transformación-destino. |
| MDM / ownership / stewardship | Gestión de datos maestros, responsable y custodio del dominio. |
| RBAC / ABAC / IAM | Control por roles, atributos y gestión de identidad/acceso. |
| PII / pseudonimización / anonimización | Información identificable, sustitución con posibilidad de enlace, reducción de identificabilidad bajo criterio verificable. |
| Encryption / TLS / KMS | Protección criptográfica en reposo/tránsito y gestión de claves. |
| OAuth2 / API key / HMAC | Marco de autorización, credencial de API y autenticación por código con secreto. |
| DAG / scheduler / dependency | Grafo dirigido acíclico de tareas, agenda y prerequisitos. |
| Retry / backoff / jitter | Reintentos, espera creciente y variación aleatoria para evitar picos. |
| Dead-letter queue | Destino de mensajes fallidos que necesitan investigación/replay. |
| Run ID / trace ID / correlation ID | Identificación de ejecución, traza y correlación de eventos entre servicios. |
| RPO / RTO | Tolerancia de pérdida de datos y objetivo de tiempo de recuperación. |
| SLA / SLO / SLI | Acuerdo de servicio, objetivo y medición del indicador. |
| p95 / MAE | Percentil 95 de una distribución / error absoluto medio de predicciones. |
| Feature / label / training / inference | Entrada de modelo, objetivo, ajuste y uso de parámetros. |
| Leakage / drift | Información no disponible en el momento de predicción / cambio en distribución o relación objetivo. |
| Feature store / model registry | Gestión de features reutilizables y versiones de modelos. |
| Embedding / cosine / vector database | Representación vectorial, medida de similitud y sistema de búsqueda por vectores. |
| RAG / top-k / grounding | Generación aumentada por recuperación, mejores k pasajes, evidencia en fuentes. |
| OCR / chunking | Reconocimiento de texto en imagen y división de documentos en unidades recuperables. |
| CRS / geometry | Sistema de referencia de coordenadas y representación geográfica. |
| Reverse ETL / data sharing | Publicación de datos preparados hacia sistemas operacionales / acceso compartido gobernado. |
