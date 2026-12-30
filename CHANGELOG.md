# Registro de cambios

Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/). Versionado [SemVer](https://semver.org/lang/es/).

## [0.1.0] — 2026-12-30

Primera versión pública.

### Añadido

**Laboratorio base (casos 01–06)**
- Pipeline `lake_lab` con adquisición desde CSV, API JSON paginada, CDC sobre SQLite, eventos JSONL, libro Excel con dos versiones de esquema e integración Gold en SQL.
- Capas Raw (con `sha256=` de procedencia), Bronze, Silver en Parquet, cuarentena, tardíos, checkpoint de CDC y auditoría por fuente.
- Documentación por caso en `docs/`, fundamentos, desafíos, soluciones y diseño para producción, con 8 esquemas SVG y galería offline.

**Laboratorio integral (casos 07–23)**
- Pipeline `advanced_lab` con 17 casos adicionales: ERP/CRM, formatos y archivos, API con webhook, SQL incremental, IoT y mensajería, object storage con particiones y compactación, lakehouse con versiones, gobierno y calidad, orquestación y recuperación, Data Warehouse y BI, machine learning, documentos no estructurados, recuperación RAG, geodatos, serving y reverse ETL, logs y observabilidad, y un caso integrador que reconcilia el conjunto.
- Dos instancias por caso: **DEMO** trazable y **REAL local** con mayor volumen, persistencia SQLite/Parquet, HTTP real en `127.0.0.1` para API y webhook, lectura real de PDF y productos Gold.
- 23 esquemas SVG de extremo a extremo y galería offline.
- Documentación por caso con recorrido, verificación, prueba negativa, conceptos y entregables; índice, glosario, mapa de tecnologías, arquitecturas y autoevaluación.

**Verificación**
- 8 pruebas (`tests/` y `advanced_tests/`) que cubren conteos, contratos, idempotencia del CDC y reconciliación del caso integrador.
- Resultados de referencia en `examples/demo/` y `examples/real/`, obtenidos de ejecuciones reales.
- Contratos de esquema legibles en `schemas/`.

**Instancias externas**
- 8 adaptadores opcionales en `optional/` (S3/MinIO, Kafka, MQTT, Delta Lake, DuckDB, PostgreSQL, Avro/ORC, Ollama) y guía de CDC con PostgreSQL, Debezium y Kafka. **No ejecutados en este entorno**, declarado explícitamente.

**Publicación y gobierno**
- Licenciamiento dual: código MIT, contenido educativo CC BY-NC-SA 4.0, con `NOTICE`, auditoría de licencias e inventarios de activos, datos y terceros.
- Guías de contribución, conducta, seguridad, soporte, instalación, estado honesto y preguntas frecuentes; estándar de desarrollo en `AGENTS.md` y roadmap.
- Integración continua: ejecución de ambos perfiles, ambas baterías de pruebas, verificación estructural de enlaces y escaneo de secretos.
- Portada SVG, insignias y plantillas de issue y pull request.

### Notas
- Todos los datos son sintéticos y el escenario de transporte público es ficticio.
- El laboratorio no implementa CDC nativa del WAL, un broker distribuido, tablas transaccionales Delta/Iceberg/Hudi ni IAM real: esos mecanismos están simulados localmente y se declaran como tales.

[0.1.0]: https://github.com/vladimiracunadev-create/integral-data-lake-and-lakehouse-lab/releases/tag/v0.1.0
