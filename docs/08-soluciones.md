# 08 — Guía de soluciones y criterios de revisión

1. CSV: archivo exportado, formato delimitado, lectura de archivo/SFTP, batch. API: servicio HTTP, JSON, GET paginado, pull. SQL: DB operativa, filas relacionales, SELECT inicial y mecanismo de cambios, incremental.
2. Captura bytes → persistencia Raw → parseo y procedencia Bronze → validación/tipado/deduplicación → Parquet Silver → carga SQL/vistas Gold. No basta renombrar una extensión.
3. Lake conserva datos heterogéneos; DWH estructura datos para consumo analítico; lakehouse incorpora gestión de tablas transaccionales sobre lake. Raw, Bronze, Silver y Gold asignan responsabilidades de conservación, interpretación, preparación y consumo.
4. Auditorías deben coincidir con README (3 pagos, 3 observaciones, 2 tarjetas, 3 abordajes, 3 rutas).
5. SHA-256 identifica una captura idéntica. Validación por clave lógica impide duplicados dentro del snapshot. No confundir deduplicar archivos/bytes con deduplicar entidades.
6. Secuencias 1-2: A pending, B active. Secuencias 3-5: A active, B eliminada, C active. Última ejecución: cero cambios nuevos, checkpoint 5.
7. E03: máximo anterior 10:09, watermark 10:04; E03 10:02 es tardío. Con 8 minutos, 10:01 es el watermark anterior y E03 se acepta.
8. Adaptador v1 y v2 al mismo contrato canónico. Prioridad declarada a v2; inválidos en cuarentena.
9. Agregar hechos por día/ruta antes de unir. Contrastar sql/gold.sql. Si se duplican las 2 observaciones de R01 al unir con los 2 pagos, se pueden sumar $3.200 en vez de $1.600.
10. Persistir páginas y sus IDs/cursor, avanzar checkpoint solo tras éxito durable, usar retry con backoff y jitter acotado donde corresponda, respetar Retry-After, controlar 429/5xx, evitar repetir efectos e identificar páginas/ciclos. El API actual es un fixture completo sin checkpoint incremental.
11. Ejemplo: raw/erp/pagos/ingestion_date=YYYY-MM-DD/batch_id=.../original.csv; registrar checksum, fuente, tamaño, conteos, fecha y versión de contrato; definir retención legal/autorizada y políticas de acceso; compactar archivos pequeños Silver cuando proceda.
12. Conservar bytes originales, almacenar metadatos y URI, ejecutar OCR/extracción autorizada, registrar confianza y controlar revisión, no afirmar que todos los documentos tienen campos confiables.
13. Evaluar: fuente/acceso y contrato claros, raw recuperable, procedencia, normalización, cuarentena, pruebas de positivo/negativo/repetición, nuevo grano definido.
14. Separar componentes; controles IAM, cifrado, segregación de entornos, catálogo, observabilidad, reintentos, reconstrucción y costos. Debe justificar alternativas según latencia/volumen, no elegir herramientas por moda.

Modelo de respuesta breve en entrevista:

> Identificaría fuentes, formatos y mecanismos de adquisición. Para archivos, un batch controlado; para API, extracción paginada; para bases transaccionales, snapshot e incremental/CDC según requerimiento. Conservaría la entrada original en almacenamiento tipo lake y registraría metadatos de procedencia. Interpretaría la representación, validaría un contrato, normalizaría tipos y separaría errores. Publicaría datos tipados en una capa preparada, por ejemplo Parquet; luego definiría granularidad, reglas de negocio y relaciones antes de integrarlos en un producto analítico SQL. Monitorearía completitud, duplicados, rechazos, checkpoints, trazabilidad y recuperación. No asumiría que todas las fuentes son iguales ni que deben perder su formato original.
